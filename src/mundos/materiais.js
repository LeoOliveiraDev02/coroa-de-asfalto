// materiais.js: asfalto molhado com reflexo, rocha, água, lava, névoa e vegetação
import * as THREE from 'three'; import { HD, temHD, texHD } from './hd.js';

const car = new THREE.TextureLoader(), cache = new Map(); export const BASE = new URL('../../recursos/', import.meta.url).href;
export const tex = (arq, { cor = false, an = 8, rep = true } = {}) => { if (cache.has(arq)) return cache.get(arq); if (temHD(arq)) { const h = texHD(arq, { an, rep, reserva: h => { car.load(BASE + arq, q => { q.flipY = true; h.isCompressedTexture = false; h.mipmaps = []; h.format = THREE.RGBAFormat; h.flipY = true; h.generateMipmaps = true; h.image = q.image; h.onUpdate = null; h.needsUpdate = true; }); } }); if (cor && !h.colorSpace) h.colorSpace = THREE.SRGBColorSpace; cache.set(arq, h); return h; } const t = car.load(BASE + arq); if (cor) t.colorSpace = THREE.SRGBColorSpace; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = an; cache.set(arq, t); return t; };
// pilha de imagens do mesmo tamanho numa textura só: o prédio escolhe a camada sem trocar de material
// na página, as fotos de cada pasta vêm num arquivo só
const PF = new Map(); export const fotos = p => { if (!PF.has(p)) PF.set(p, fetch(BASE + p + '/fotos.bin').then(r => { if (!r.ok) throw new Error(p); return r.arrayBuffer(); }).then(b => { const n = new DataView(b).getUint32(0, true), I = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))); return k => URL.createObjectURL(new Blob([new Uint8Array(b, 4 + n + I[k][0], I[k][1])], { type: 'image/webp' })); })); return PF.get(p); };
export function texPilha(nome, arqs, w, h, { cor = false, an = 8 } = {}) { if (cache.has(nome)) return cache.get(nome).pilha; const n = arqs.length, d = new Uint8Array(w * h * 4 * n), t = new THREE.DataArrayTexture(d, w, h, n), f = { image: null, pilha: t }; cache.set(nome, f); if (cor) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = an; t.unpackAlignment = 4; const q = document.createElement('canvas'); q.width = w; q.height = h; const x = q.getContext('2d', { willReadFrequently: true }); x.globalCompositeOperation = 'copy'; let ok = 0; arqs.forEach((a, i) => { const im = new Image(); im.crossOrigin = 'anonymous'; const fim = () => { if (++ok === n) { t.needsUpdate = true; f.image = true; } }; im.onload = () => { x.drawImage(im, 0, 0, w, h); d.set(x.getImageData(0, 0, w, h).data, i * w * h * 4); fim(); }; im.onerror = fim; const pasta = a.split('/')[0]; if (globalThis.PAK && /^(gente|predios|rua)$/.test(pasta)) fotos(pasta).then(F => { im.src = F(a.split('/')[1]); }, fim); else im.src = BASE + a; }); return t; }
export const CIDADE = new Set(['tx/asphalt_02_d.webp', 'tx/asphalt_02_n.webp', 'tx/concrete_wall_008_d.webp', 'tx/forrest_ground_01_d.webp', 'tx/asphalt_04_d.webp', 'tx/asphalt_04_n.webp', 'tx/leafy_grass_d.webp', 'tx/aerial_grass_rock_d.webp', 'tx/aerial_grass_rock_n.webp', 'tx/forest_leaves_02_d.webp']);
// ao trocar de reino, solta as texturas em alta que só o reino anterior usava
export function soltaHD() { for (const [k, t] of cache) if (t.hd && k.startsWith('tx/') && !CIDADE.has(k)) { t.dispose(); cache.delete(k); } }
export function soltaCeu(k0) { for (const [k, t] of cache) if (t.hd && k.startsWith('ceu/') && k !== k0) { t.dispose(); cache.delete(k); } }
export const esperar = () => new Promise(r => { const g = THREE.DefaultLoadingManager; const f = () => { if (!HD.abertos && [...cache.values()].every(t => t.image)) r(); else setTimeout(f, 40); }; f(); setTimeout(r, temHD('dentro') ? 90000 : 25000); });

// uniformes comuns a tudo que está na pista
export const Q = { fino: true }; // fino: ladrilho hexagonal, relevo de detalhe e ondas de pingo (desligado em aparelhos fracos)
export const U = { chuva: { value: 0 }, tempo: { value: 0 }, molhado: { value: 0 }, sol: { value: new THREE.Vector3(0, 1, 0) }, neCor: { value: new THREE.Color() }, neSol: { value: new THREE.Color() }, ne: { value: new THREE.Vector4(.004, 0, .02, 0) }, ruido: { value: null }, ondas: { value: null }, refl: { value: null }, reflM: { value: new THREE.Matrix4() }, reflF: { value: 0 }, reflN: { value: new THREE.Vector3(0, 1, 0) }, clarao: { value: 0 }, lamp: { value: new THREE.Vector4(0, 0, 0, 0) }, lampCor: { value: new THREE.Color(0) }, folhas: { value: 0 }, somL: { value: null }, somLM: { value: new THREE.Matrix4() }, somLF: { value: 0 } };
// sombra dos prédios ao longe (sombralonge.js): vale fora do quadrado da sombra fina
const SOML = `uniform sampler2D uSomL; uniform mat4 uSomLM; uniform float uSomLF; float somLonge(vec4 n4){ vec3 n=n4.xyz/n4.w; vec2 bq=min(n.xy,1.-n.xy); float b=n.z>1.?0.:smoothstep(.0,.05,min(bq.x,bq.y)); if(b>=1.) return 1.; vec3 q=(uSomLM*vec4(gW+gN*(gN.y>.7?3.2:.45),1.)).xyz*.5+.5; vec2 e=min(q.xy,1.-q.xy); float f=smoothstep(0.,.06,min(e.x,e.y)); if(f<=0.||q.z>1.) return 1.; float z=q.z-.0011; vec2 t=q.xy*2048.-.5,k=fract(t); ivec2 i=ivec2(floor(t)); vec4 d=vec4(texelFetch(uSomL,i,0).r,texelFetch(uSomL,i+ivec2(1,0),0).r,texelFetch(uSomL,i+ivec2(0,1),0).r,texelFetch(uSomL,i+ivec2(1,1),0).r); d=step(vec4(z),d); float s=mix(mix(d.x,d.y,k.x),mix(d.z,d.w,k.x),k.y); return mix(1.,s,f*(1.-b)); }\n`, LFB = THREE.ShaderChunk.lights_fragment_begin.replace(/(getShadow\( directionalShadowMap[^;]*;)/, '$1\n if(uSomLF>0.) directLight.color*=somLonge(vDirectionalShadowCoord[ i ]);');
export const GL = /* glsl */`
uniform float uTempo,uChuva,uMolhado,uReflF,uClarao,uFolhas; uniform vec3 uSol,uNeCor,uNeSol; uniform vec4 uNe; uniform sampler2D uRuido,uOndas,uRefl; uniform mat4 uReflM; uniform vec3 uReflN; uniform vec4 uLamp; uniform vec3 uLampCor;
float nr(vec2 p){return texture2D(uRuido,p).r;} float nr2(vec2 p){return texture2D(uRuido,p).g;}
// névoa com altura: x densidade, y altura base, z queda, w distância inicial
vec3 neblina(vec3 c, vec3 d, float D){ float yc=cameraPosition.y-uNe.y, ym=max(yc+d.y*min(D,400.)*.5,0.); float q=max(D-uNe.w,0.)*uNe.x*exp(-ym*uNe.z); q*=.72+.56*nr((cameraPosition.xz+d.xz*min(D,260.)*.6)*.0021+uTempo*.0016); float f=1.-exp(-q*q*.35-q*.75); float s=pow(max(dot(d,uSol),0.),7.); return mix(c,(uNeCor+uNeSol*s)*(1.+uClarao*2.5),clamp(f,0.,1.)); }`;
// Ladrilho hexagonal com mistura por altura (Mikkelsen 2022, versão reduzida): a textura não se repete
const HEX = /* glsl */`
vec2 hx(vec2 p){ vec2 r=mat2(127.1,311.7,269.5,183.3)*p; return fract(sin(r)*43758.5453); }
void hexa(vec2 st,out vec2 v1,out vec2 v2,out vec2 v3,out vec3 w){ st*=3.4641016; vec2 q=vec2(st.x-st.y*.57735027,st.y*1.15470054); vec2 b=floor(q); vec3 t=vec3(fract(q),0.); t.z=1.-t.x-t.y; float s=step(0.,-t.z),s2=2.*s-1.; w=vec3(-t.z*s2,s-t.y*s2,s-t.x*s2); v1=b+vec2(s); v2=b+vec2(s,1.-s); v3=b+vec2(1.-s,s); }
mat2 giro(vec2 v){ float a=hx(v+7.).x*6.2831853; float c=cos(a),s=sin(a); return mat2(c,-s,s,c); }
struct Lad{ vec2 a,b,c; mat2 A,B,C; vec3 w; };
Lad ladrilho(vec2 u){ Lad l; vec2 p,q,r; hexa(u,p,q,r,l.w); l.A=giro(p); l.B=giro(q); l.C=giro(r); l.a=l.A*u+hx(p); l.b=l.B*u+hx(q); l.c=l.C*u+hx(r); return l; }
vec4 corHex(sampler2D t,vec2 u,inout Lad l){ vec2 dx=dFdx(u),dy=dFdy(u); vec4 a=textureGrad(t,l.a,l.A*dx,l.A*dy),b=textureGrad(t,l.b,l.B*dx,l.B*dy),c=textureGrad(t,l.c,l.C*dx,l.C*dy); vec3 w=l.w*l.w*l.w*(.12+vec3(a.a,b.a,c.a)-.41); w=max(w,1e-4); w/=w.x+w.y+w.z; l.w=w; return a*w.x+b*w.y+c*w.z; }
vec3 nrmHex(sampler2D t,vec2 u,Lad l){ vec2 dx=dFdx(u),dy=dFdy(u); vec3 a=textureGrad(t,l.a,l.A*dx,l.A*dy).xyz,b=textureGrad(t,l.b,l.B*dx,l.B*dy).xyz,c=textureGrad(t,l.c,l.C*dx,l.C*dy).xyz; vec2 n=(a.xy*2.-1.)*l.A*l.w.x+(b.xy*2.-1.)*l.B*l.w.y+(c.xy*2.-1.)*l.C*l.w.z; return vec3(n,dot(vec3(a.z,b.z,c.z),l.w)); }`;
// anéis de pingo nas poças
export const ANEIS = /* glsl */`vec2 aneis(vec2 p){ vec2 r=vec2(0.); for(int k=0;k<2;k++){ float e=k==0?2.3:3.7; vec2 q=p*e+float(k)*17.3,i=floor(q),f=fract(q)-.5; float h=fract(sin(dot(i,vec2(127.1,311.7)))*43758.5453),t=fract(uTempo*(1.1+h*.7)+h*13.); vec2 c=(vec2(h,fract(h*57.3))-.5)*.5; float d=length(f-c),R=t*.46; float o=sin((d-R)*62.)*smoothstep(.09,.0,abs(d-R))*(1.-t)*smoothstep(.5,.38,d); r+=(f-c)/max(d,.02)*o; } return r; }`;
const uni = s => { for (const [k, v] of Object.entries(U)) s.uniforms['u' + k[0].toUpperCase() + k.slice(1)] = v; };

// Veste um material comum: posição no mundo, névoa própria e trechos extras de shader
export function vestir(m, { chave = 'x', vert = '', vertBeg = '', cab = '', cor = '', rug = '', normal = '', luz = '', fim = '', extra = {} } = {}) {
  if (Q.fino) m.defines = { ...m.defines, FINO: 1 }; const antes = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { antes?.(s, r); uni(s); Object.assign(s.uniforms, extra);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 gW; varying vec2 gS; varying vec3 gN;' + vert).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + vertBeg)
      .replace('#include <project_vertex>', `#include <project_vertex>\n{ mat4 M=modelMatrix;\n#ifdef USE_INSTANCING\nM=M*instanceMatrix;\n#endif\n${vertBeg.includes('gW=') ? '' : 'gW=(M*vec4(transformed,1.)).xyz;'} gN=normalize(mat3(M)*objectNormal); gS=uv; }`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 gW; varying vec2 gS; varying vec3 gN;\n' + GL + '\n' + SOML + 'float gPoca=0.,gFilme=0.; vec3 gNm=vec3(0.);\n' + cab)
      .replace('#include <map_fragment>', cor ? '{\n' + cor + '\n}' : '#include <map_fragment>').replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + rug)
      .replace('#include <lights_fragment_begin>', LFB).replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + normal).replace('#include <aomap_fragment>', '#include <aomap_fragment>\n' + luz)
      .replace('#include <opaque_fragment>', fim + '\n#include <opaque_fragment>').replace('#include <fog_fragment>', '').replace('#include <tonemapping_fragment>', '{ vec3 v=gW-cameraPosition; float D=length(v); gl_FragColor.rgb=neblina(gl_FragColor.rgb,v/D,D); }\n#include <tonemapping_fragment>'); };
  const k0 = m.customProgramCacheKey?.bind(m); m.customProgramCacheKey = () => (k0 ? k0() : '') + 'v' + chave + Q.fino; m.fog = false; return m;
}
const mundoNormal = 'normal=normalize((viewMatrix*vec4(N,0.)).xyz);';
const lampPoca = `{ // luz dos postes desenhada no chão (barata: não usa luz de verdade)
  if(uLamp.x>0.){ float ds=abs(mod(gS.x+uLamp.x*.5,uLamp.x)-uLamp.x*.5); float dl=abs(gS.y)-uLamp.y; float h=uLamp.z; float p=1./pow(1.+(ds*ds+dl*dl)/(h*h),1.7); reflectedLight.directDiffuse+=diffuseColor.rgb*uLampCor*p; } }`;
const BORDA_SOL = f => `{ vec3 v=normalize(gW-cameraPosition); float t=pow(max(dot(v,uSol),0.),3.); if(t>.01){ float nv=clamp(-dot(v,normalize(gN)),0.,1.); reflectedLight.directDiffuse+=diffuseColor.rgb*uNeSol*pow(1.-nv,3.)*t*${f}; } }`;
const sombraFolhas = 'if(uFolhas>0.){ vec2 q=gW.xz-uSol.xz/max(uSol.y,.15)*gW.y; float k=smoothstep(.40,.60,nr(q*.021)*.65+nr2(q*.047)*.35); float f=mix(1.,.12+.88*k,uFolhas); reflectedLight.directDiffuse*=f; reflectedLight.directSpecular*=f; }';

export function matPista({ t = 'asfalto', base = 'asphalt_02', esc = 7, tom = '#ffffff', rug = .86, metal = 0, linhas = 'centro', meia = 6.5, brilho = 1 }) {
  const m = new THREE.MeshStandardMaterial({ color: tom, roughness: rug, metalness: metal, side: THREE.DoubleSide });
  const marca = { nada: '', centro: 'float l=gS.y,al=abs(l); float gst=.62+.5*nr(gS*.09); float fx=max(ln(al-.17,.055,px),0.); c=mix(c,vec3(.62,.40,.045)*gst,fx*step(.3,gst)); c=mix(c,vec3(.62,.61,.57)*gst,ln(al-(MEIA-.55),.075,px));',
    corrida: 'float l=gS.y,al=abs(l); float gst=.7+.4*nr(gS*.09); c=mix(c,vec3(.66,.65,.62)*gst,ln(al-(MEIA-.45),.09,px)); float d=step(.5,fract(gS.x/12.)); c=mix(c,vec3(.6)*gst,ln(al-2.05,.06,px)*d*.8);',
    faixas: 'float l=gS.y,al=abs(l); float gst=.65+.45*nr(gS*.09); c=mix(c,vec3(.7,.7,.68)*gst,ln(al-(MEIA-.5),.08,px)); float d=step(.55,fract(gS.x/9.)); c=mix(c,vec3(.7)*gst,ln(al-1.95,.065,px)*d);',
    canal: 'float al=abs(gS.y); float j=abs(fract(gS.x/12.)-.5)*12.; c*=1.-.75*smoothstep(.045,.02,abs(j-5.97)); c*=1.-.5*ln(al-(MEIA-.9),.02,px); float pf=smoothstep(.05,.03,length(vec2(mod(gS.x,1.5)-.75,al-(MEIA-.55)))); c=mix(c,c*1.7,pf); c*=1.-.30*exp(-pow((al-1.0)/.5,2.));',
    gelo: 'float r1=nr(gS*vec2(.013,.10)+.3), r2=nr2(gS*.045); float tr=smoothstep(.47,.5,r1)*smoothstep(.53,.5,r1); c=mix(c,vec3(.85,.93,1.),tr*.7); c=mix(c,vec3(.10,.27,.36),smoothstep(.35,.7,r2)*.65); c=mix(c,vec3(.86,.91,.95),smoothstep(3.6,6.2,abs(gS.y)+3.*r2-1.));', neon: 'vec2 g=abs(fract(gS*vec2(.25,.5))-.5); float ln2=smoothstep(.47,.5,max(g.x,g.y)); c=mix(c*.35,c,1.-ln2);' }[linhas].replaceAll('MEIA', meia.toFixed(2));
  const E = esc.toFixed(2), al = t === 'asfalto' || t === 'pedra' ? 1 : 0;
  return vestir(m, { chave: 'pista' + t + linhas + base + esc, extra: { tD: { value: tex(`tx/${base}_d.webp`, { cor: true, an: 16 }) }, tN: { value: tex(`tx/${base}_n.webp`, { an: 16 }) } },
    cab: 'uniform sampler2D tD,tN; vec3 gK=vec3(0.,0.,.8); float gDet=0.; float ln(float x,float w,float px){ return 1.-smoothstep(w,w+max(px,.012),abs(x)); }\n#ifdef FINO\n' + HEX + ANEIS + '\n#endif',
    cor: `vec2 q=gS.yx/${E}; float px=length(fwidth(gS)); float D0=length(gW-cameraPosition);
      #if defined(FINO) && ${t === 'asfalto' || t === 'gelo' ? 1 : 0}
      Lad L=ladrilho(q*.5); vec4 a=corHex(tD,q*.5*2.,L); { vec2 u=q*.5*2.; gK=nrmHex(tN,u,L); }
      #else
      vec4 a=texture2D(tD,q); gK=texture2D(tN,q).xyz; gK.xy=gK.xy*2.-1.;
      #endif
      vec4 b=texture2D(tD,q*.31+.31); float alt=a.a*1.7-.7; gDet=(1.-smoothstep(4.,16.,D0)); vec3 mi=texture2D(tD,q*6.3).rgb; float lm=dot(mi,vec3(.33)); vec3 c=diffuse*mix(a.rgb,b.rgb,.28)*(.74+.56*nr2(gS*.011)); c*=mix(1.,.55+lm*2.6,gDet*${al ? '.45' : '.18'}); { vec3 k2=texture2D(tN,q*6.3).xyz; gK.xy+=(k2.xy*2.-1.)*gDet*.55; }
      ${marca}
      ${t === 'asfalto' ? `float bor=exp(-pow((abs(gS.y)-1.15)/.55,2.))*(.5+nr(vec2(gS.x*.004,gS.y*.2))); c*=1.-.42*bor; gK.xy*=1.-.45*bor; gK.z=mix(gK.z,.62,bor*.6);
      float rem=smoothstep(.62,.64,nr2(floor(gS*vec2(.021,.30))*.173)); vec2 rb=fract(gS*vec2(.021,.30)); float bd=min(min(rb.x*47.,(1.-rb.x)*47.),min(rb.y*3.3,(1.-rb.y)*3.3)); c*=1.-.16*rem; c*=1.-.45*rem*(1.-smoothstep(.02,.05+px,bd));
      float fr=smoothstep(.60,.72,nr(vec2(gS.x*.0031,.37)))*smoothstep(.045+px,.0,abs(abs(gS.y-1.2*sin(gS.x*.011))-.80)-.09)*smoothstep(.25,.6,nr(gS*vec2(.03,.6))); c*=1.-.55*fr;` : ''}
      float rel=nr(gS*vec2(.017,.043))*.6+nr2(gS*vec2(.006,.02)+.5)*.4+.10*exp(-pow((abs(gS.y)-1.6)/.8,2.)); gPoca=smoothstep(.50,.575,rel+(.5-alt)*.10)*uMolhado; gFilme=uMolhado; c*=mix(1.,.42,gFilme)*mix(1.,.55,gPoca); diffuseColor.rgb=c;`,
    rug: `roughnessFactor=clamp(roughnessFactor*(.55+.60*gK.z),.04,1.); roughnessFactor=mix(roughnessFactor,.26+.30*gK.z,gFilme); roughnessFactor=mix(roughnessFactor,.045,gPoca);`,
    normal: `{ vec3 k=gK; vec3 dx=dFdx(gW),dy=dFdy(gW); vec2 ux=dFdx(gS),uy=dFdy(gS); float dt=ux.x*uy.y-uy.x*ux.y; dt=dt<0.?-1.:1.; vec3 T=normalize((dx*uy.y-dy*ux.y)*1e4+vec3(1e-9))*dt,B=normalize((dy*ux.x-dx*uy.x)*1e4+vec3(1e-9))*dt; vec3 N=normalize(gN)*(gl_FrontFacing?1.:-1.); float dc=length(gW-cameraPosition),at=1.-smoothstep(30.,110.,dc);
      float f=mix(1.,.5,gFilme)*(1.-gPoca)*at; N=normalize(N+T*k.y*f+B*k.x*f); if(uMolhado>0.){ vec2 r=texture2D(uOndas,gW.xz*.9+uTempo*vec2(.05,.03)).xy*2.-1.+texture2D(uOndas,gW.zx*2.3-uTempo*.11).xy*2.-1.; r*=.6;
      #ifdef FINO
      if(uChuva>0.&&dc<34.) r+=aneis(gS)*7.*uChuva*(1.-smoothstep(12.,34.,dc));
      #endif
      gNm=vec3(r.x,0.,r.y); N=normalize(N+gNm*.024*gPoca*at); } ${mundoNormal} }`,
    luz: `{ ${sombraFolhas} ${lampPoca}
      if(uReflF>0.){ vec3 V=normalize(cameraPosition-gW); float nv=max(dot(V,normalize(gN)*(gl_FrontFacing?1.:-1.)),0.); float F=.025+.975*pow(1.-nv,4.6); float k=max(gFilme*.42,gPoca)*uReflF*${brilho.toFixed(2)}; vec4 p=uReflM*vec4(gW,1.); vec2 u=p.xy/p.w; float D=length(gW-cameraPosition); vec3 s=vec3(0.); float w=0.; float j=fract(sin(dot(gl_FragCoord.xy,vec2(12.98,78.2)))*43758.5); float esp=mix(.085,.010,gPoca)/(1.+D*.012);
        for(int i=0;i<7;i++){ float t=(float(i)+j)/7.; float e=(t*t)*esp*(mod(float(i),2.)<1.?1.:-.45); float q=1.-t*.6; s+=min(texture2D(uRefl,u+vec2(gNm.x*.006+(j-.5)*.35*e,e+gNm.z*.012)).rgb,vec3(12.))*q; w+=q; } s/=w;
        vec2 bd=smoothstep(vec2(-.004),vec2(.008),u)*smoothstep(vec2(1.004),vec2(.992),u); k*=bd.x*bd.y*step(0.,p.w)*smoothstep(.955,.992,dot(normalize(gN)*(gl_FrontFacing?1.:-1.),uReflN)); reflectedLight.indirectSpecular=mix(reflectedLight.indirectSpecular,s*F*1.25,clamp(k*1.6,0.,1.)); } }` });
}

const RUGOSO = 'uniform sampler2D tD,tN,tG,tGn; vec3 pesos(vec3 n){ vec3 w=pow(abs(n),vec3(5.)); return w/(w.x+w.y+w.z); }\nvec4 tri(sampler2D t,vec3 p,vec3 w){ vec4 a=texture2D(t,p.zy),b=texture2D(t,p.xz),c=texture2D(t,p.xy); vec3 k=w*(.35+vec3(a.a,b.a,c.a)); k/=k.x+k.y+k.z; return a*k.x+b*k.y+c*k.z; }\n#ifdef FINO\n' + HEX + '\n#endif\n';
// Rocha com projeção triplanar + chão nas partes planas, misturados pela altura de cada textura
export function matTerreno({ rocha = 'rock_face_03', chao = null, escR = 9, escG = 6, tomR = '#ffffff', tomG = '#ffffff', corte = [.55, .80], rug = .92, molha = 1, luzPista = true, brilhoG = null, lado = THREE.FrontSide, emis = '' }) {
  const m = new THREE.MeshStandardMaterial({ roughness: rug, side: lado }), g = chao || rocha, eR = escR.toFixed(1), eG = escG.toFixed(1);
  return vestir(m, { chave: 'ter' + rocha + g + escR + escG + corte + luzPista + brilhoG + molha + emis.length, extra: { tD: { value: tex(`tx/${rocha}_d.webp`, { cor: true }) }, tN: { value: tex(`tx/${rocha}_n.webp`) }, tG: { value: tex(`tx/${g}_d.webp`, { cor: true }) }, tGn: { value: tex(`tx/${g}_n.webp`) }, cR: { value: new THREE.Color(tomR) }, cG: { value: new THREE.Color(tomG) } }, cab: RUGOSO + ' uniform vec3 cR,cG; float gK=0.,gRg=.8; vec3 gD=vec3(0.);',
    cor: `vec3 n=normalize(gN),w=pesos(n); float D0=length(gW-cameraPosition),pt=1.-smoothstep(9.,38.,D0); float mv=nr(gW.xz*.013),mv2=nr2(gW.xz*.05); gK=${chao ? `smoothstep(${corte[0].toFixed(2)},${corte[1].toFixed(2)},n.y+.35*(mv2-.5))` : '0.'}; vec4 r=vec4(0.),q=vec4(0.); vec3 dr=vec3(0.),dg=vec3(0.); float rr=.85,rg=.85;
      if(gK<.995){ vec3 p=gW/${eR}; r=mix(tri(tD,p,w),tri(tD,p*.213+.37,w),mix(.55,.30,pt)); r.rgb*=cR*(.60+.8*nr2(gW.xz*.004+gW.y*.006)); r.rgb*=mix(1.,.72+.56*r.a,pt); vec3 a=texture2D(tN,p.zy).xyz,b=texture2D(tN,p.xz).xyz,c=texture2D(tN,p.xy).xyz; rr=dot(vec3(a.z,b.z,c.z),w); vec2 a2=a.xy*2.-1.,b2=b.xy*2.-1.,c2=c.xy*2.-1.;
        if(pt>0.){ vec3 e=p*4.7; a2+=(texture2D(tN,e.zy).xy*2.-1.)*pt*.6; b2+=(texture2D(tN,e.xz).xy*2.-1.)*pt*.6; c2+=(texture2D(tN,e.xy).xy*2.-1.)*pt*.6; } dr=vec3(0.,a2.y,a2.x)*w.x+vec3(b2.x,0.,b2.y)*w.y+vec3(c2.x,c2.y,0.)*w.z; }
      if(gK>.005){ vec2 u=gW.xz/${eG};
        #ifdef FINO
        Lad L=ladrilho(u); q=corHex(tG,u,L); vec3 k=nrmHex(tGn,u,L);
        #else
        q=texture2D(tG,u); vec3 k=texture2D(tGn,u).xyz; k.xy=k.xy*2.-1.;
        #endif
        vec4 q2=texture2D(tG,gW.zx/${(escG * 4.3).toFixed(1)}); q=mix(q,q2,.30); q.rgb*=cG*(.60+.84*mv); rg=k.z; if(pt>0.){ k.xy+=(texture2D(tGn,u*5.1).xy*2.-1.)*pt*.45; } dg=vec3(k.x,0.,-k.y); }
      float h=clamp((gK-.5)*2.2+(q.a-r.a)*1.1*step(.005,gK)*step(gK,.995)+.5,0.,1.); h=gK<.005?0.:gK>.995?1.:smoothstep(.25,.75,h); gK=h; vec3 c=mix(r.rgb,q.rgb,h); gRg=mix(rr,rg,h); gD=mix(dr*1.25,dg*1.05,h); gFilme=uMolhado*${molha.toFixed(1)}; gPoca=gFilme*h*smoothstep(.60,.70,mv2+(.62-q.a)*.35)*smoothstep(.93,.985,n.y); diffuseColor.rgb=c*mix(1.,.55,gFilme)*mix(1.,.6,gPoca);`,
    rug: 'roughnessFactor=clamp(roughnessFactor*(.45+.72*gRg),.05,1.); roughnessFactor=mix(roughnessFactor,.22+.32*gRg,gFilme*.85); roughnessFactor=mix(roughnessFactor,.06,gPoca);' + (brilhoG !== null ? `roughnessFactor=mix(roughnessFactor,${brilhoG.toFixed(2)},gK*.7);` : ''),
    normal: `{ vec3 N=normalize(gN)*(gl_FrontFacing?1.:-1.); N=normalize(N+gD*(1.-gPoca)); ${mundoNormal} }`,
    luz: `{ ${sombraFolhas} ${luzPista ? lampPoca : ''} ${BORDA_SOL('.55')} }`, fim: emis }); }

export function matAgua({ cor = '#04191b', raso = '#1f7a68', esc = 14, forca = .32, espuma = 1, brilho = 1 }) { // uv.x = profundidade
  const m = new THREE.MeshStandardMaterial({ color: cor, roughness: .07, metalness: 0 });
  return vestir(m, { chave: 'agua' + esc + forca, extra: { cRaso: { value: new THREE.Color(raso) } }, cab: 'uniform vec3 cRaso; vec3 gA=vec3(0.);',
    cor: `vec2 q=gW.xz/${esc.toFixed(1)}; float t=uTempo; vec2 a=texture2D(uOndas,q+t*vec2(.018,.011)).xy*2.-1.,b=texture2D(uOndas,q*2.7-t*vec2(.031,.02)).xy*2.-1.,c=texture2D(uOndas,q*.23+t*vec2(.005,-.004)).xy*2.-1.; gA=vec3(a.x+b.x*.55+c.x,0.,a.y+b.y*.55+c.y); float D=length(gW-cameraPosition); gA*=${forca.toFixed(2)}/(1.+D*.007);
      float p=gS.x; vec3 k=mix(cRaso,diffuse,1.-exp(-max(p,0.)*.35)); float e=smoothstep(1.5,.0,p+nr(gW.xz*.05+t*.012)*1.6-.55)*smoothstep(.36,.62,nr(gW.xz*.11-t*.02)); if(p<4.&&D<140.){ vec2 w=gW.xz*.22; vec2 d=(vec2(nr2(w*.35+t*.02),nr(w*.31-t*.017))-.5)*.9; float c1=abs(nr(w*.42+d+t*.021)-.5),c2=abs(nr2(w*.57-d-t*.026)-.5); float ca=pow(1.-smoothstep(0.,.16,c1+c2*.55),2.2); k+=mix(cRaso,vec3(.9,1.,.86),.55)*ca*exp(-max(p,0.)*.75)*smoothstep(0.,.25,p)*(1.-smoothstep(70.,140.,D))*clamp(uSol.y*3.,0.,1.)*(.35+dot(uNeSol,vec3(.6))); } k=mix(k,vec3(.75,.82,.80),e*${espuma.toFixed(1)}); gPoca=e; diffuseColor.rgb=k;`, rug: 'roughnessFactor=mix(roughnessFactor,.6,gPoca);', normal: `{ vec3 N=normalize(vec3(0.,1.,0.)+gA); ${mundoNormal} }`,
    luz: `{ ${lampPoca} if(uReflF>0.){ vec3 V=normalize(cameraPosition-gW); float nv=max(dot(V,normalize(vec3(0.,1.,0.)+gA*.6)),0.); float F=.02+.98*pow(1.-nv,5.); vec4 p=uReflM*vec4(gW,1.); vec2 u=p.xy/p.w+gA.xz*vec2(.07,.14); vec3 s=min(texture2D(uRefl,u).rgb,vec3(10.)); reflectedLight.indirectSpecular=mix(reflectedLight.indirectSpecular,s*F*${brilho.toFixed(2)},uReflF*(1.-gPoca)); } }` }); }

export function matLava() { const m = new THREE.MeshStandardMaterial({ color: '#0b0807', roughness: .9 });
  return vestir(m, { chave: 'lava', extra: { tD: { value: tex('tx/dark_rock_d.webp', { cor: true }) } }, cab: 'uniform sampler2D tD; float gQ=0.;', cor: `float t=uTempo*.006; vec2 q=gW.xz*.0075; vec2 d=vec2(nr2(q*.7+t),nr2(q*.7-t+.4))-.5; q+=d*.22; float a=abs(nr(q+t*.6)-.5)*2.,b=abs(nr(q*2.3-t)-.5)*2.; float r=pow(1.-a,9.)*1.1+pow(1.-b,14.)*.6+smoothstep(.60,.78,nr2(q*.55+t*.4))*1.0; gQ=r; diffuseColor.rgb=texture2D(tD,gW.xz*.05).rgb*.6;`,
    fim: 'outgoingLight+=mix(vec3(1.,.085,.008),vec3(1.,.42,.07),smoothstep(.35,1.4,gQ))*smoothstep(.12,1.1,gQ)*7.5;' }); }
export function matNuvemMar(cor) { const m = new THREE.MeshStandardMaterial({ color: cor, roughness: 1, transparent: false });
  return vestir(m, { chave: 'nmar', cor: 'vec2 q=gW.xz*.0022; float t=uTempo*.0016; float n=nr(q+t)*.6+nr2(q*2.3-t)*.4; diffuseColor.rgb=diffuse*(.35+1.1*n);' }); }

// Peças de modelos escaneados: molham na chuva
export const matPeca = (m, { tom = null, rug = null, esc = 1 } = {}) => { const c = m.clone(); c.onBeforeCompile = () => { }; if (tom) c.color.multiply(new THREE.Color(tom)); if (rug !== null) c.roughness = rug; if (c.normalMap) c.normalScale.setScalar(esc); return vestir(c, { chave: 'peca' + c.uuid.slice(0, 4), rug: 'roughnessFactor=mix(roughnessFactor,min(roughnessFactor,.38),uMolhado); diffuseColor.rgb*=mix(1.,.62,uMolhado);', luz: sombraFolhas + BORDA_SOL('.9') }); };
export const matSimples = (o, x = {}) => vestir(new THREE.MeshStandardMaterial(o), { chave: 's' + JSON.stringify(x).length, rug: 'roughnessFactor=mix(roughnessFactor,min(roughnessFactor,.30),uMolhado*.9); diffuseColor.rgb*=mix(1.,.7,uMolhado);', luz: sombraFolhas, ...x });
export const matLuz = (cor, i = 6) => vestir(new THREE.MeshStandardMaterial({ color: 0, emissive: cor, emissiveIntensity: i, roughness: 1 }), { chave: 'luz' });

// Vegetação: cartões com foto de árvores escaneadas que viram para a câmera
export function vegetacao(nome, { quadros, larg, alt, tom = '#ffffff', corte = .42, vento = .02, pend = false, trans = .5, cruz = false, cheio = 1, poda = 0, some = null, pontos = '' }) {
  const g = new THREE.PlaneGeometry(1, 1, 1, pend ? 6 : 3); g.translate(0, pend ? -.5 : .5, 0); const m = new THREE.MeshStandardMaterial({ map: tex(`veg/${nome}_d.webp`.replace('musgo_d', 'musgo'), { cor: true, an: 4, rep: false }), color: tom, roughness: .9, alphaTest: corte, side: THREE.DoubleSide, alphaToCoverage: true }), temN = nome !== 'musgo';
  const mat = vestir(m, { chave: 'veg' + poda + cheio + nome + temN + pend + cruz, extra: { tN: { value: temN ? tex(`veg/${nome}_n.webp`, { rep: false }) : null }, quad: { value: quadros }, dim: { value: new THREE.Vector2(larg, alt) }, vento: { value: vento }, trans: { value: trans }, ...(some ? { uRaio: some } : {}) },
    vert: (some ? 'uniform float uRaio; varying float vSome; ' : '') + 'attribute vec4 dado; uniform float quad,vento,uTempo; uniform vec2 dim; varying vec2 vQ; varying vec3 vR; varying float vT;',
    vertBeg: `vec3 o=(modelMatrix*instanceMatrix*vec4(0.,0.,0.,1.)).xyz; ${some ? 'vSome=smoothstep(uRaio,uRaio-9.,length(o.xz-cameraPosition.xz));' : ''} vec3 dc=cameraPosition-o; dc.y=0.; dc=normalize(dc+vec3(1e-4)); ${cruz ? 'dc=normalize(vec3(sin(dado.w),0.,cos(dado.w)));' : ''} vec3 rt=vec3(dc.z,0.,-dc.x)*dado.z; float h=${pend ? '-position.y' : 'position.y'}; float bal=sin(uTempo*1.3+o.x*.13+o.z*.17)*vento*h*h; vec3 W=o+rt*(position.x*dim.x*dado.y+bal*dim.y*dado.y)+vec3(0.,position.y*dim.y*dado.y,0.); gW=W; vQ=vec2((uv.x+dado.x)/quad,uv.y); vR=vec3(dc.z,0.,-dc.x)*dado.z; vT=dado.w; transformed=(inverse(modelMatrix*instanceMatrix)*vec4(W,1.)).xyz;`,
    cab: (some ? 'varying float vSome; ' + pontos : '') + 'uniform sampler2D tN; uniform float trans,quad; varying vec2 vQ; varying vec3 vR; varying float vT;', cor: `${some ? 'if(vSome>=pontos()) discard;' : ''} vec4 k=texture(map,vQ,-.8); diffuseColor.rgb=diffuse*k.rgb*(.78+.44*fract(vT*7.31))*mix(1.,.68,uMolhado); float lod=max(length(dFdx(vQ)),length(dFdy(vQ)))*900.; { float bx=fract(vQ.x*quad)*(1.); bx=min(bx,1.-bx); k.a*=smoothstep(.0,.16,bx-.07*nr2(vec2(vQ.y*3.1,vT))-.02*sin(vQ.y*70.)); } diffuseColor.a=k.a*${cheio.toFixed(1)}*(1.+max(0.,log2(max(lod,1.)))*.10);${poda ? ` diffuseColor.a*=step(${poda.toFixed(2)}+.12*abs(vQ.x*${quadros}.-floor(vQ.x*${quadros}.)-.5)+.05*sin(vQ.x*90.),vQ.y);` : ''}`,
    normal: `{ vec3 F=normalize(cross(vR,vec3(0.,1.,0.))); if(dot(F,cameraPosition-gW)<0.)F=-F; vec3 k=${temN ? 'texture2D(tN,vQ).xyz*2.-1.' : 'vec3(0.,.3,.95)'}; vec3 N=normalize(vR*k.x+vec3(0.,1.,0.)*k.y+F*max(k.z,.15)); ${mundoNormal} }`,
    luz: `{ vec3 v=normalize(gW-cameraPosition); float c=pow(max(dot(v,uSol),0.),4.); ${''}
      #if NUM_DIR_LIGHTS>0
      reflectedLight.directDiffuse+=diffuseColor.rgb*directionalLights[0].color*c*trans*.5;
      #endif
      ${sombraFolhas} reflectedLight.indirectSpecular*=.35; }` });
  // sombra: o cartão vira para o sol, assim a árvore projeta a própria silhueta
  const sd = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: m.map, alphaTest: .4, side: THREE.DoubleSide }); sd.onBeforeCompile = s => { s.uniforms.uSol = U.sol; s.uniforms.quad = { value: quadros }; s.uniforms.dim = { value: new THREE.Vector2(larg, alt) }; s.uniforms.cheio = { value: cheio };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 dado; uniform float quad; uniform vec2 dim; uniform vec3 uSol; varying vec2 vQ;').replace('#include <project_vertex>', 'vec3 o=(modelMatrix*instanceMatrix*vec4(0.,0.,0.,1.)).xyz; vec3 dc=normalize(vec3(uSol.x,0.,uSol.z)+vec3(1e-4)); vec3 W=o+vec3(dc.z,0.,-dc.x)*dado.z*position.x*dim.x*dado.y+vec3(0.,position.y*dim.y*dado.y,0.); vQ=vec2((uv.x+dado.x)/quad,uv.y); vec4 mvPosition=viewMatrix*vec4(W,1.); gl_Position=projectionMatrix*mvPosition;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vQ; uniform float cheio;').replace('#include <map_fragment>', 'diffuseColor.a=texture2D(map,vQ).a*cheio;' + (poda ? ` diffuseColor.a*=step(${poda.toFixed(2)},vQ.y);` : '')); }; sd.customProgramCacheKey = () => 'vegsombra' + poda;
  return { geo: g, mat, sombra: sd, raio: Math.max(larg, alt) }; }

// Cartões aditivos (brilhos) e partículas macias
export const matBrilho = (cor, { tam = 1, aditivo = true } = {}) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: aditivo ? THREE.CustomBlending : THREE.NormalBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, uniforms: { c: { value: new THREE.Color(cor) }, tam: { value: tam }, uNe: U.ne, ganho: { value: 1 } }, vertexShader: 'uniform float tam; varying vec2 q; varying float vF; uniform vec4 uNe; void main(){ q=position.xy*2.; vec4 o=modelViewMatrix*instanceMatrix*vec4(0.,0.,0.,1.); float e=length(instanceMatrix[0].xyz); float D=length(o.xyz); vF=exp(-D*uNe.x*.55); o.xyz*=1.-min(.35/D,.5); o.xy+=position.xy*tam*e*(1.+D*.012); gl_Position=projectionMatrix*o; }', fragmentShader: 'uniform vec3 c; uniform float ganho; varying vec2 q; varying float vF; void main(){ float r=length(q); if(r>1.)discard; float a=pow(1.-r,3.)*.55+exp(-r*r*70.)*2.2; gl_FragColor=vec4(c*a*vF*ganho,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
