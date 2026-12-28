# creditos.py: junta autor e licença de cada modelo usado e escreve recursos/carros/creditos.json (tela Créditos) e recursos/CREDITOS.md
import json,re
R='/home/claude/coroa/'; V={}
for f in('veic','cidade'):
  for v in json.load(open(f'/home/claude/modelos/{f}.json')): V.setdefault(v['u'][:8],v)
le=lambda a:[l.split('|')[0] for l in open(R+a) if l.strip() and l[0]!='#']
pred=[k[:8] for k,q in json.load(open('/home/claude/pred/pred.json')).items() if q.get('t')!='x']
NL={'by':'CC BY 4.0','by-sa':'CC BY-SA 4.0','cc0':'CC0'}
L=[['Volvo S90 Recharge (Free)','lazercar','CC BY 4.0','https://sketchfab.com/3d-models/9462b07c10244fd4a28d86846dc9e3a9','Carros'],['Three Cylinder Naked Street Bike','Jamie Hamel-Smith','CC BY 4.0','https://sketchfab.com/3d-models/0897a975845647919728095d117a6255','Motos']]; S=set()
def poe(ids,g):
  for k in ids:
    if k in S or k in('sedan90','tri9'): continue
    S.add(k); v=V[k]; assert v['l'] in NL,(k,v['l']); L.append([v['n'],v['a'],NL[v['l']],v['url'],g])
poe(le('tools/real/nomes.txt'),'Carros'); poe(le('tools/real/motos.txt'),'Motos'); poe([q['id'] for q in json.load(open('/home/claude/real/auto/trafego.json'))],'Trânsito'); poe(pred,'Prédios'); poe(['02cc6c3b'],'Capacete')
json.dump(L,open(R+'recursos/carros/creditos.json','w'),ensure_ascii=False,separators=(',',':'))
m=open(R+'recursos/CREDITOS.md').read().split('\n## Modelos reais (0.9)')[0].rstrip()+'\n\n## Modelos reais (0.9)\nAchados na biblioteca Objaverse (Sketchfab). **Todos foram modificados:** separados em partes, medidas acertadas, marcas e placas trocadas, níveis de detalhe e sombras refeitos. As duas obras CC BY-SA continuam CC BY-SA também na versão modificada.\n\n- Pessoas da rua, motoristas e pilotos: Microsoft Rocketbox, licença MIT (`tools/gente/LICENCA-ROCKETBOX.txt`), com captura de movimento da própria coleção\n- Céus da cidade: Poly Haven, CC0 (kloofendal_38d_partly_cloudy, table_mountain_1, rocky_ridge, kloofendal_28d_misty, overcast_soil, kloppenheim_07, drackenstein_quarry)\n- Calçadas: fotos do Poly Haven, CC0\n- Descompressão das malhas: meshoptimizer (MIT)\n'
for g in('Carros','Motos','Trânsito','Prédios','Capacete'):
  l=[x for x in L if x[4]==g]
  if l: m+=f'\n### {g}\n'+''.join(f'- [{re.sub(r"[][|]","",x[0]).strip()}]({x[3]}), de {x[1]}, {x[2]}\n' for x in l)
open(R+'recursos/CREDITOS.md','w').write(m); print(len(L),'modelos')
