# lugares.py <lug.txt>: escreve src/dados/lugares.js (onde senta o motorista de cada carro) e o guidão, banco e pés de cada moto em malha.json
import json,sys
R='/home/claude/coroa/'; L={}
for l in open(sys.argv[1]):
  k,v=l.split(' ',1); v=json.loads(v)[0]
  if v: L[k]=[round(v['x'],2),round(v['y'],2),round(v['z'],2),round(v['inc'],2),round(v['esc'],2)]
# medidos na mão: conversíveis em que o vidro não entrega a posição
L.update({'24a6c74a':[.30,.47,-.52,-.35,.96],'2c60afeb':[.38,.70,.22,-.22,1],'c5f0c7c1':[.27,.36,-.62,-.40,.95],'95d32cdd':[.33,.47,-.42,-.42,1],'a6136aca':[.33,.46,-.22,-.34,.97],'e7867fbd':[.33,.55,.12,-.15,1],'8fbee4a4':[.36,.58,.32,-.18,1],'606da1c9':[.36,.88,-.18,-.10,1]})
for k,(a,b) in {'5ef9b845':(.50,.02),'26ef15ad':(.52,-.02),'d999506c':(.42,.05),'0b5f1ace':(.42,.05),'fa6c6113':(.42,-.12),'7df4c677':(.42,.08),'b4e5ecc0':(.56,-.06),'2c2fcccd':(.74,-.10),'6e29dc0e':(.48,.18),'18668777':(.59,.35),'96c16ea6':(.36,-.20),'9db97175':(.38,.05),'0f46c24f':(.45,-.48),'e4087350':(.72,.0),'7ec4815d':(.27,.0),'bbcbdc69':(.50,-.05),'7b882dc2':(.62,-.20),'a73b3cde':(.57,.35),'a361c0f7':(.68,.20),'6f5f115c':(.86,1.15),'7d859878':(.55,.30),'f809616e':(.47,.30)}.items():
  if k in L: L[k][1:3]=[a,b]; L[k][3]=-.30
for k in open(R+'tools/real/semlugar.txt').read().split(): L.pop(k,None)
open(R+'src/dados/lugares.js','w').write('// gerado por tools/real/lugares.py: quadril do motorista (x, altura, z), inclinação e tamanho, por carro\nexport const LUGARES = '+json.dumps(L,separators=(',',':'))+';\n'); print(len(L),'carros com motorista')
s=lambda x,y,z:[[x,y,z],[-x,y,z]]; SC,NA,CU,CR,ES='scooter naked custom cross esporte'.split()
G={'2205f4e6':(s(.25,.97,.25),0,-.36,.755,SC),'7ca014ea':(s(.32,.92,.23),0,-.30,.80,SC),'4210c0c2':(s(.27,.95,.29),0,-.30,.79,SC),'1929d76e':(s(.25,.99,.22),0,-.30,.79,SC),'732b948d':(s(.38,.69,.28),0,-.34,.39,CU),'c530d12c':(s(.33,1.17,.18),0,-.30,.89,NA),'efdf8ed2':(s(.33,1.09,.14),0,-.36,.715,CU),'7e6a98a8':(s(.34,1.18,.23),0,-.22,.955,CR),'735aa885':(s(.34,1.18,.23),0,-.22,.955,CR),'fe8cd726':(s(.26,.725,.12),0,-.42,.52,CU),'b05f485e':(s(.42,1.10,.20),0,-.42,.765,CU),'0d0aee26':([[.25,.685,.40],[-.26,.755,.42]],0,-.24,.82,ES),'dddd830a':(s(.30,.93,.44),0,-.30,.82,ES),'a4610817':([[.30,1.02,.20],[-.34,1.075,.28]],0,-.35,.79,NA),'4a97f0f8':(s(.29,.89,.42),0,-.28,.83,ES),'158b48d5':([[.09,.80,.46],[-.38,.865,.53]],-.14,-.24,.81,ES),'30be28bf':([[.44,1.01,.14],[-.10,1.26,.46]],.13,-.36,.86,NA),'e9aa8595':([[.25,1.005,.12],[-.36,1.21,.51]],0,-.30,.90,NA),'d607e800':([[.17,.97,.06],[-.29,1.16,.50]],0,-.32,.87,SC),'4a5be6d1':([[.25,.93,.20],[-.31,1.115,.55]],0,-.28,.84,NA),'46978b70':([[.48,1.145,.10],[-.36,1.055,.25]],.13,-.40,.78,CU),'79dc0029':([[.27,.96,.17],[-.43,1.175,.46]],0,-.36,.74,CU)}
C=json.load(open('/home/claude/real/auto/carros.json'))
for k,(m,x,z,b,t) in G.items():
  f=R+f'recursos/real/{k}/malha.json'; J=json.load(open(f)); g=dict(maos=m,x0=x,zb=z,banco=b,jeito=t); J['guia'].update(g); C[k]['guia']=g; json.dump(J,open(f,'w'),separators=(',',':'))
json.dump(C,open('/home/claude/real/auto/carros.json','w'))
