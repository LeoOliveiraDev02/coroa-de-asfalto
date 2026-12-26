// tinta.js: pintura com verniz, metálico, perolado, fosco, cromado, camaleão e carbono. Vidros, colunas, vãos de porta e adesivos saem no mesmo desenho.
import * as THREE from 'three';
import { CLIMA, IBL, GOTAS } from '../brilho.js';
import { AMASSA } from './malha.js';
export const ACAB = { // rugosidade, metal, verniz, flocos, perolado
  solida: [.42, 0, 1, 0, 0], metalica: [.34, .55, 1, 1, .15], perolada: [.36, .30, 1, .6, 1], fosca: [.62, .10, 0, 0, 0], acetinada: [.40, .45, .25, .3, .1], cromada: [.05, 1, .3, 0, 0], candy: [.22, .85, 1, .7, .35], camaleao: [.28, .75, 1, .5, 2], carbono: [.45, 0, .8, 0, 0], escovada: [.30, 1, .1, 0, 0], ferrugem: [.92, .15, 0, 0, 0] };
export function matTinta({ cor = '#b03a1c', cor2 = null, teto = null, acab = 'metalica', vidro = .035, dano, vinil = null, simples = false } = {}) {
  const u = { uCor: { value: new THREE.Color(cor) }, uCor2: { value: new THREE.Color(cor2 || cor) }, uTeto: { value: new THREE.Color(teto || cor) }, uTetoF: { value: teto ? 1 : 0 }, uCapoC: { value: 0 }, uPara: { value: new THREE.Vector4(.5, .5, 0, 0) }, uFin: { value: new THREE.Vector4(...ACAB[acab].slice(0, 4)) }, uPer: { value: ACAB[acab][4] }, uTipo: { value: acab === 'carbono' ? 1 : acab === 'ferrugem' ? 2 : acab === 'escovada' ? 3 : 0 }, uVid: { value: vidro }, uVidCor: { value: new THREE.Color('#0b1013') }, uEixo: { value: new THREE.Vector4() }, uArq: { value: new THREE.Vector4() }, uJan: { value: new THREE.Vector4(.9, -.86, .05, .8) }, uPortas: { value: new THREE.Vector4(-9, -9, -9, 0) }, uCapo: { value: new THREE.Vector4(9, 9, -9, -9) }, uFriso: { value: new THREE.Vector4(.02, .02, .02, .35) }, uDim: { value: new THREE.Vector4(4.4, 1.8, 1.4, 0) }, uDano: { value: dano }, tVin: { value: vinil }, uVinF: { value: vinil ? 1 : 0 }, uSuj: { value: 0 }, uChuvaC: CLIMA.chuva, uCubo: CLIMA.cubo, uCuboF: CLIMA.cuboF, uCuboG: CLIMA.cuboG };
  const m = simples ? new THREE.MeshStandardMaterial({ roughness: .4, metalness: .3, side: THREE.DoubleSide }) : new THREE.MeshPhysicalMaterial({ clearcoat: 1, clearcoatRoughness: .03, side: THREE.DoubleSide }); m.u = u;
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 reg; varying vec4 vReg; varying vec3 vOP,vON; uniform vec4 uDano[8];').replace('#include <begin_vertex>', '#include <begin_vertex>\nvReg=reg; vOP=position; vON=normal; ' + AMASSA);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec4 vReg; varying vec3 vOP,vON; uniform vec3 uCor,uCor2,uTeto,uVidCor; uniform vec4 uPara; uniform vec4 uFin,uEixo,uArq,uJan,uPortas,uCapo,uFriso,uDim,uDano[8]; uniform float uPer,uTipo,uVid,uTetoF,uCapoC,uVinF,uSuj; uniform sampler2D tVin; uniform float uChuvaC,uCuboF,uCuboG; uniform samplerCube uCubo; uniform mat3 normalMatrix;
${GOTAS} float gPl=0.,gV=0.,gT=0.,gCarb=0.,gRis=0.; float h1(vec3 p){ return fract(sin(dot(p,vec3(12.98,78.23,37.7)))*43758.5453); }
float faixa(float a,float b,float x){ float w=fwidth(x)*.8+1e-5; return smoothstep(a-w,a+w,x)*(1.-smoothstep(b-w,b+w,x)); }
float linha(float x,float l){ float w=fwidth(x); return (1.-smoothstep(l,l+w*1.2,abs(x)))*clamp(l*2./max(w,1e-5),.25,1.); }
float ruV(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(h1(i),h1(i+vec3(1,0,0)),f.x),mix(h1(i+vec3(0,1,0)),h1(i+vec3(1,1,0)),f.x),f.y),mix(mix(h1(i+vec3(0,0,1)),h1(i+vec3(1,0,1)),f.x),mix(h1(i+vec3(0,1,1)),h1(i+vec3(1,1,1)),f.x),f.y),f.z); }`)
      .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
      if(vReg.x<.5&&vReg.y<.57){ vec2 a=vec2(vOP.y-uEixo.y,vOP.z-uEixo.x),b=vec2(vOP.y-uEixo.w,vOP.z-uEixo.z); if(abs(vOP.x)>uDim.w&&(length(a)<uArq.x||length(b)<uArq.y)) discard; }`)
      .replace('#include <map_fragment>', `
      vec3 tinta=uCor; float topo=step(1.5,vReg.x)+step(vReg.x,.5)*smoothstep(.60,.66,vReg.y);
      if(vReg.x>.5){ tinta=mix(tinta,uTeto,uTetoF); }
      if(vReg.x<.5&&vReg.y>.6&&vOP.z>uCapo.y) gCarb=uCapoC;
      if(uVinF>0.){ vec2 q=topo>.5?vec2((vOP.z+uDim.x*.5)/uDim.x,clamp(.5-vOP.x/uDim.y,0.,1.)):vec2(vOP.x>0.?1.-(vOP.z+uDim.x*.5)/uDim.x:(vOP.z+uDim.x*.5)/uDim.x,clamp(vOP.y/uDim.z,0.,1.)); vec4 k=texture2D(tVin,vec2(q.x,q.y*.5+(topo>.5?0.:.5))); tinta=mix(tinta,k.rgb,k.a); }
      // vãos: portas, capô e porta-malas
      float vao=0.; if(vReg.x<.5){ float lat=1.-smoothstep(.50,.56,vReg.y); float al=smoothstep(uDim.z*.13,uDim.z*.15,vOP.y); vao=max(vao,lat*al*max(linha(vOP.z-uPortas.x-(vOP.y-.6)*.12,.003),max(linha(vOP.z-uPortas.y,.003),linha(vOP.z-uPortas.z+(vOP.y-.6)*.25,.003))*1.)); vao=max(vao,lat*linha(vOP.y-uDim.z*.145,.003)*faixa(uPortas.z<-8.?uPortas.y:uPortas.z,uPortas.x,vOP.z));
        float tp=smoothstep(.58,.62,vReg.y),xc=abs(vOP.x); vao=max(vao,tp*max(linha(xc-uCapo.x+(vOP.z-uCapo.y)*.05,.003)*faixa(uCapo.y,9.,vOP.z),linha(vOP.z-uCapo.y,.003)*step(xc,uCapo.x))); { float tr=1.-smoothstep(uEixo.z-uArq.y*.96,uEixo.z-uArq.y*.96+.01,vOP.z),fr=smoothstep(uEixo.x+uArq.x*.96-.01,uEixo.x+uArq.x*.96,vOP.z),cr=step(.55,-vON.z),cf=step(.55,vON.z); vao=max(vao,max(tr*linha(vOP.y-uPara.y,.0035),fr*linha(vOP.y-uPara.x,.0035))); vao=max(vao,cr*linha(xc-uPara.w+(vOP.y-uPara.y)*-.10,.0035)*step(uPara.y,vOP.y)*step(.01,uPara.w)); if(uPara.z>.5){ float b=max(tr*faixa(uPara.y-.17,uPara.y-.012,vOP.y),fr*faixa(uPara.x-.17,uPara.x-.012,vOP.y)); gPl=max(gPl,b); float ri=linha(fract((vOP.y-uPara.y)*18.)-.5,.03); vao=max(vao,b*ri*.6); } float ba=(tr+fr)*(1.-smoothstep(uPara.x*0.+.235,.245,vOP.y))*step(uPara.z,.5); gPl=max(gPl,ba); }
        if(uCapo.w>-8.) vao=max(vao,tp*max(linha(xc-uCapo.z,.003)*step(vOP.z,uCapo.w),linha(vOP.z-uCapo.w,.003)*step(xc,uCapo.z))); }
      // vidros e colunas
      float friso=0.; if(vReg.x>.5&&vReg.x<1.5){ float a=vReg.y*6.2831853,c=cos(a),s=sin(a),t=vReg.z; float ladoF=step(abs(c),abs(s)); float xf=abs(s)/max(abs(c),1e-3),zf=c/max(abs(s),1e-3); float v=0.,moldura=0.;
        if(ladoF>.5){ v=faixa(uJan.y,uJan.x,zf)*faixa(.10,.90,t); moldura=faixa(uJan.y-.035,uJan.x+.03,zf)*faixa(.06,.94,t); float cb=1.-faixa(uJan.z-.035,uJan.z+.035,zf); if(uJan.w<0.) cb*=1.-faixa(-uJan.w-1.-.03,-uJan.w-1.+.03,zf); v*=cb; }
        else if(c>0.){ v=faixa(-1.,.90,xf)*faixa(.05,.95,t); moldura=faixa(-1.,.955,xf)*faixa(.02,.985,t); }
        else { v=faixa(-1.,.86,xf)*faixa(.12,.92,t); moldura=faixa(-1.,.92,xf)*faixa(.07,.97,t); }
        gV=v; friso=moldura*(1.-v); }
      vec3 rq=normalize(vON); if(uPer>0.){ float nv=pow(1.-abs(dot(normalize(vViewPosition),normalize(vNormal))),uPer>1.5?1.1:2.2); vec3 c2=uPer>1.5?mix(uCor2,uCor2.gbr,smoothstep(.45,.95,nv)):uCor2; tinta=mix(tinta,c2,clamp(nv*min(uPer,1.),0.,1.)); }
      if(uTipo>1.5&&uTipo<2.5){ float n=ruV(vOP*7.)*.6+ruV(vOP*23.)*.4; tinta=mix(tinta*.75,mix(vec3(.20,.075,.03),vec3(.36,.15,.06),ruV(vOP*41.)),smoothstep(.42,.60,n)); }
      gCarb=max(gCarb,step(.5,uTipo)*step(uTipo,1.5)); if(gCarb>.5){ vec2 q=topo>.5?vOP.xz:vOP.zy; q*=170.; vec2 i=floor(q); float tr=mod(i.x+i.y*2.,4.)<2.?1.:.35; float k=1.-smoothstep(.3,.9,length(fwidth(q))); tinta=vec3(.017,.018,.020)*mix(.68,tr,k); }
      float ris=0.; for(int i=0;i<8;i++) if(uDano[i].w>0.){ float l=length(vOP-uDano[i].xyz); ris=max(ris,smoothstep(.75,.15,l)*uDano[i].w); } if(ris>0.){ float n=ruV(vec3(vOP.x*9.,vOP.y*40.,vOP.z*6.)); gRis=smoothstep(.62,.75,n*.75+ris*.42)*step(.02,ris); tinta=mix(tinta,vec3(.20,.20,.20),gRis); }
      tinta=mix(tinta,vec3(.022,.022,.023),gPl); float suj=uSuj*smoothstep(.55,.05,vOP.y)*(.5+.7*ruV(vOP*6.)); tinta=mix(tinta,vec3(.16,.125,.085),clamp(suj,0.,.85));
      vec3 vd=uVidCor; diffuseColor.rgb=mix(mix(mix(tinta,vec3(.012),vao),uFriso.rgb,friso),vd,gV); gT=clamp(vao+friso,0.,1.);`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(mix(gPl>.5?.62:gCarb>.5?.42:uFin.x+gRis*.4,uFriso.w,gT),uVid,gV);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=(1.-gV)*(1.-gT)*(1.-gPl)*(gCarb>.5?0.:uFin.y)*(1.-gRis*.6);')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      { float k=1.-smoothstep(.35,1.1,length(fwidth(vOP*1400.))); vec3 c=floor(vOP*1400.); normal=normalize(normal+normalMatrix*(vec3(h1(c),h1(c+7.),h1(c+13.))-.5)*.36*k*uFin.w*(1.-gV)*(1.-gT)); if(uTipo>2.5) normal=normalize(normal+normalMatrix*vec3(0.,(h1(floor(vec3(0.,vOP.y*900.,0.)))-.5)*.12,0.)); }`)
      .replace('#include <envmap_physical_pars_fragment>', IBL)
      .replace('#include <clearcoat_normal_fragment_maps>', '#include <clearcoat_normal_fragment_maps>\n#ifdef USE_CLEARCOAT\nif(uChuvaC>0.){ float mg; vec3 g=gotas(vOP,normalize(vON),mg); clearcoatNormal=normalize(clearcoatNormal+normalMatrix*g*uChuvaC); }\n#endif')
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n#ifdef USE_CLEARCOAT\nmaterial.clearcoat=mix(gCarb>.5?.9:uFin.z*(1.-gRis),.0,max(gPl,max(gT,gV))); \n#endif')
      .replace('#include <aomap_fragment>', '{ float b=smoothstep(-.02,.42,vOP.y); float ao=mix(.42,1.,b)*mix(1.,.55,step(vOP.y,.30)*0.); reflectedLight.indirectDiffuse*=ao; reflectedLight.indirectSpecular*=mix(.55,1.,b); }'); };
  m.customProgramCacheKey = () => 'tinta' + simples; return m; }
export function acabar(m, { cor, cor2, teto, acab, vidro }) { const u = m.u, A = ACAB[acab] || ACAB.metalica; if (cor) u.uCor.value.set(cor); u.uCor2.value.set(cor2 || cor || '#fff'); u.uTetoF.value = teto ? 1 : 0; if (teto) u.uTeto.value.set(teto); u.uFin.value.set(...A.slice(0, 4)); u.uPer.value = A[4]; u.uTipo.value = acab === 'carbono' ? 1 : acab === 'ferrugem' ? 2 : acab === 'escovada' ? 3 : 0; if (vidro) { u.uVidCor.value.set(vidro.cor || '#0b1013'); u.uVid.value = vidro.rug ?? .035; } }
