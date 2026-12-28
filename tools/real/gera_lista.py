# gera_lista.py: junta nomes.txt com as medidas de cada carro pronto e escreve src/dados/reais.js
import re,json,os
B='/home/claude/coroa/'; RE=B+'recursos/real/'; LOG='/home/claude/real/auto/log/'
slug=lambda s:re.sub(r'[^a-z0-9.]+','-',s.lower())
NM={'Emigê':('|Roadster|GT|Cup','#7a1f24'),'Morgana':('|Plus|Super|Aero','#5a6b4a'),'Delória':('|Turbo|Ouro|Tempo','#9aa0a4'),'Mahendra':('AX|LX|Adventure|Rock','#8a4a2a'),'Ópelo':('|Sport|OPC|Cup','#c8b02a'),'Suzunaga Carros':('GL|GLX|Sport|Cup','#2a62a8'),'Triunfal Carros':('|TC|Sprint|Rallye','#3b5a40'),'Saabá':('SE|Aero|Viggen|Turbo X','#3c4a5a'),'Rôver':('HSE|Autobiografia|SVR|Dinâmica','#2f4a3a'),'Volgá':('Luxo|Export|Sport|Rally','#8c2f2a')}
RN={'Suzunaga':'Suzunaga','Triunfal':'Triunfal'}
cat=open(B+'src/dados/carros.js').read(); marcas=re.findall(r"^\['([^']+)', '",cat,re.M)
LI={}; NO={}; VE={}; CO={}
for l in open(B+'tools/real/nomes.txt'):
    if l[0]=='#' or not l.strip(): continue
    i,m,n,v=l.strip().split('|'); nome=n.split(';')[0]; J=json.load(open(f'{RE}{i}/malha.json')); p=J['p']; k=slug(m+'.'+nome)
    if ';' in n: NO.setdefault(m,[]).append(n)
    elif m not in marcas or not re.search(re.escape(nome)+';',cat): raise SystemExit(f'nome não existe: {m} {nome}')
    LI[k]=dict(pasta=i,p={q:p[q] for q in('L','W','H','wb','R')},tex={},volante=.4,saidas=[[round(p['W']*.27,2),.30,round(-p['L']/2+.08,2),0],[round(-p['W']*.27,2),.30,round(-p['L']/2+.08,2),0]]); VE[k]=v; CO[k]=json.load(open(f'{LOG}{i}.json'))['cor']
    if not any(q['mat']=='tinta' for q in J['partes']): LI[k]['semTinta']=1
VE['volvar.s-noventa']='02'; VE['moto.yamara.mt-zero-nove']='015'
nv={m:[*NM.get(m,NM.get(m+' Carros'))] for m in NO if m not in marcas}
d=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
MO=B+'tools/real/motos.txt'; LM={}
if os.path.exists(MO):
    for l in open(MO):
        if l[0]=='#' or not l.strip(): continue
        i,m,n,v=l.strip().split('|'); J=json.load(open(f'{RE}{i}/malha.json')); p=J['p']; k='moto.'+slug(m+'.'+n.split(';')[0]); LM[k]=dict(pasta=i,moto=1,p={q:p[q] for q in('L','W','H','wb','R','RT') if q in p},tex={},saida=[-.17,.33,-.45]); VE[k]=v; CO[k]=json.load(open(f'{LOG}{i}.json'))['cor']
        if not any(q['mat']=='tinta' for q in J['partes']): LM[k]['semTinta']=1
        if ';' in n: NO.setdefault('moto:'+m,[]).append(n)
open(B+'src/dados/reais.js','w').write('// gerado por tools/real/gera_lista.py: medidas dos modelos reais, linhas novas do catálogo, versões à venda e cor original\n'+f'export const LISTA = {d({**LI,**LM})};\nexport const NOVOS = {d(NO)};\nexport const MARCAS_NOVAS = {d(nv)};\nexport const VERSOES = {d(VE)};\nexport const COR_REAL = {d(CO)};\n')
print(len(LI),'carros',sum(len(VE[k]) for k in LI)+2,'versões',len(LM),'motos',sum(len(VE[k]) for k in LM)+3,'versões; marcas novas',list(nv))
