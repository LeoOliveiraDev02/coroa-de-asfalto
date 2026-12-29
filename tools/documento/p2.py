from base import *
C2=json.load(open(D+'cat2.json'))
# ---------------- 5
cap('A cidade','Nova Piratininga lembra São Paulo sem copiar nenhuma rua. É gerada por contas: não existe um arquivo de mapa. O mesmo sorteio, com as mesmas sementes, dá sempre a mesma cidade.')
cru('<div class="mapa">'+open(D+'s/mapa.svg').read()+'</div>','Mapa inteiro, desenhado a partir de `src/jogo/mapa.js`. Azul: rio e lago. Verde: parques e praças. Cinza: pátios. Os números são os lugares da tabela abaixo.')
h2('Como o mapa é feito')
ol('Uma **grade de 128 metros** é entortada por senos, para as ruas não ficarem retas demais. As contas usam a posição na grade (u, v); o desenho usa a posição no mundo (x, z). `paraMundo` e `paraGrade` convertem uma na outra.','A cada quatro linhas há uma **avenida** (21 m de largura). As outras são **ruas** (11 m). A linha 36 de cada lado e as duas margens do rio são **expressas** (29 m): o Rodoanel e a Marginal Tietezinho. Só avenidas cruzam o rio.','O **bairro** de cada quarteirão é o centro de bairro mais perto. Ele decide altura, tipo de prédio, tamanho de lote, calçada, árvores e murais.','Cada quarteirão é cortado em **lotes** por divisões sucessivas. São 5.513 quarteirões construídos, com 113.441 lotes, 146 parques, 163 praças e 178 pátios.','O **relevo** é uma soma de ondas com dois morros. O mais alto, no Jaraguari, soma cerca de 62 m. Perto do rio o terreno fica plano.','No fim das ruas pequenas há uma mureta e a **serra com mata**. Toda avenida entra num **túnel** e sai do lado oposto do mapa, na mesma velocidade.')
B=[('Centro Velho','22 a 95 m','Prédios antigos de pedra e reboco, lojas no térreo'),('Avenida Paulistana','45 a 165 m','Torres comerciais e de vidro'),('Faria Leme','40 a 190 m','Torres de vidro, as mais altas'),('Jardim Europeu','6 a 13 m','Casas baixas, recuo maior, muito verde'),('Vila Madalência','6 a 34 m','Sobrados e prédios baixos, murais'),('Moocaí','8 a 17 m','Galpões de tijolo e murais'),('Itaquerinha','5 a 15 m','Sobrados e lojas em lotes estreitos'),('Morro do Jaraguari','5 a 12 m','Casas em lotes mínimos, no morro'),('Santanópolis','8 a 60 m','Mistura de comércio e moradia'),('Porto Seco','9 a 19 m','Galpões grandes e contêineres'),('Santo Amarelo','9 a 62 m','Mistura de comércio e moradia'),('Interlagoas','5 a 22 m','Baixo, perto do autódromo'),('Campo de Marta','7 a 15 m','Baixo e plano'),('Cidade Tiradentinho','5 a 24 m','Sobrados e prédios baixos')]
tab(['Bairro','Altura dos prédios','Jeito'],B,larg=[26,20,54])
grade([('f/clima-dia.jpg','Centro Velho'),('f/b-paulistana.jpg','Avenida Paulistana'),('f/b-faria.jpg','Faria Leme'),('f/b-jardim.jpg','Jardim Europeu'),('f/b-mooca.jpg','Moocaí'),('f/b-leste.jpg','Itaquerinha'),('f/b-morro.jpg','Morro do Jaraguari'),('f/b-porto.jpg','Porto Seco')],'Oito dos 14 bairros, de dia.',2)
h2('Lugares')
LG=[('Garagem do Ponto 13','Base do jogador'),('Oficina do Jamanta','Mecânica'),('Rua das Autopeças','Peças'),('Concessionária Nova Era','Carros novos'),('Feirão do Seu Nonô','Usados'),('Duas Rodas Santanópolis','Motos'),('Leilão do Pátio','Leilão'),('Beco do Mudo','Mercado escondido'),('Gás & Glória','Nitro'),('Banca do Risada','Apostas'),('Autódromo Valverde','Corridas da Glória'),('Portal da Mesa','Portais'),('Pinturas Spray & Fé','Pintura')]
tab(['Nº','Lugar','Para quê','Nº','Lugar','Para quê'],[[i+1,*LG[i],*( [i+8,*LG[i+7]] if i+7<13 else ['','',''])] for i in range(7)],larg=[5,26,18,5,26,20])
h2('O que existe na rua')
ul('**Ruas** com faixas, remendos, tampas de bueiro, trilhas polidas de pneu, óleo no meio da faixa, riscos de freada antes do cruzamento e folhas na sarjeta. Tudo desenhado por conta, no mesmo material do chão.','**Fios** entre os postes, que balançam; **folhas e papéis** levados pelo vento e pelo rastro do carro; **pombos** que fogem; **vapor** nos bueiros (`rua.js`).','**Semáforos** que o trânsito respeita, placas, pórticos, passarelas, letreiros gigantes que desabam se o carro bater no pé (`letreiro.js`).','**Doze objetos de calçada** em 3D: lixeira, caçamba, sacos, dois bancos, hidrante, ponto de ônibus, quadro de luz, cone, paraciclo, bicicleta e banca.')
grade([('f/aerea-1.jpg','Centro Velho visto de cima. Perto, modelos completos; ao longe, caixas com fotos do próprio prédio'),('f/tunel.jpg','Túnel que liga os dois lados do mapa')],'A cidade de cima e a sua borda.',2)
h3('O que quebra')
p('Cada objeto tem peso, velocidade mínima para quebrar, som e tipo de caco. Lixeira, banco e bicicleta voam. Poste, semáforo e árvore tombam. Hidrante solta água por 14 segundos. Poste de concreto, pórtico, passarela e contêiner param o carro.')
tab(['Objeto','Peso','Quebra a partir de','Objeto','Peso','Quebra a partir de'],[['Cone','4 kg','1 km/h','Hidrante','110 kg','14 km/h'],['Saco de lixo','14 kg','3 km/h','Semáforo','150 kg','23 km/h'],['Bicicleta','14 kg','3 km/h','Poste de luz','190 kg','29 km/h'],['Lixeira','26 kg','4 km/h','Ponto de ônibus','260 kg','20 km/h'],['Banco','70 kg','9 km/h','Árvore','420 kg','45 km/h'],['Quadro de luz','95 kg','18 km/h','Caçamba','520 kg','9 km/h']])
fig('f/b-madalena.jpg','Batida na Vila Madalência: o ponto da calçada cedeu, os cacos voam e o pedestre corre.',w=1400)
fim()
# ---------------- 6
cap('Clima e hora do dia','São dez climas. Cada um tem céu fotografado, sol na posição da foto, cor de névoa, exposição, contraste e regras próprias para poste, janela e chão molhado.')
CK=['dia','tarde','por','anoitecer','noite','chuva','nublado','tempestade','manha','neblina'];CNM=['Dia claro','Fim de tarde','Pôr do sol','Anoitecer','Noite','Noite de garoa','Garoa de dia','Tempestade','Amanhecer','Neblina']
tab(['Clima','Céu','Altura do sol','Luz de poste e janela','Chão','Extra'],[
['Dia claro','dia','40°','apagada','seco','ar tremendo de calor'],['Fim de tarde','sol','24°','apagada','seco','raios de sol'],['Pôr do sol','ouro','9°','32%','seco','sol dourado, sombra comprida'],['Anoitecer','tarde','6°','85%','úmido',''],['Noite','noite','lua a 38°','100%','úmido','reflexo dos postes'],['Noite de garoa','garoa','50°','100%','molhado','chuva, gotas na lente'],['Garoa de dia','pesado','50°','22%','molhado','chuva'],['Tempestade','pesado','50°','55%','molhado','chuva 60% mais forte, raio e trovão'],['Amanhecer','cirros','13°','14%','pouco úmido','raios de sol'],['Neblina','nevoa','27°','20%','úmido','névoa cerca de 9 vezes mais densa que de dia']],larg=[17,11,14,19,14,25])
p('Tudo isso está numa tabela só, `CLIMAS`, no começo de `src/jogo/mundo.js`. Criar um clima novo é copiar uma linha e trocar os valores.')
for i,q in ((0,4),(4,10)): grade([(f'f/clima-{k}.jpg',n) for k,n in list(zip(CK,CNM))[i:q]],'Climas no mesmo ponto da Avenida Consolação Tardia'+(', primeira parte.' if i==0 else ', segunda parte.'),2,w=880)
fim()
# ---------------- 7
cap('Portais e rali','Treze mundos com pista própria, terreno, vegetação e clima. Mais uma serra nevada para o rali.')
p('As pistas são feitas de peças: reta, curva inclinada, onda, loop e parafuso. Um programa (`tools/gerar_pistas.mjs`) sorteia as peças, recusa as que se cruzam e só aceita a pista quando a volta perfeita calculada passa de 2 minutos e 50 segundos. Por isso nenhuma corrida de portal pode ser vencida em menos de 2:40.')
PT=json.load(open(D+'s/pistas.json'))
W=[('serra','Serra da Lua','13,7','3:01','noite','Estrada de montanha entre pinheiros, com paredão de um lado e abismo do outro','rocha aérea, chão de floresta, cascalho'),
('charco','Charco dos Antigos','15,7','2:55','noite','Árvores gigantes com musgo sobre água parada','lama de floresta, areia e pedra, chapa de metal, casca'),
('sucata','Vale da Sucata','14,6','2:53','tarde, chuva','Montanhas de carros velhos, tambores e guindastes. 7 loopings','ferro ondulado, cascalho'),
('sertao','Sertão','15,4','2:56','tarde','Asfalto quente, terra vermelha e serra no horizonte','terra vermelha, paredão'),
('metropole','Metrópole','14,1','2:52','tarde, chuva','Viaduto molhado entre prédios acesos. 3 espirais','asfalto, concreto'),
('mar','Mar de Pedra','16,1','2:53','tarde','Torres de rocha saindo de um mar verde. 5 loopings e 2 espirais','paredão'),
('penhasco','Beira do Penhasco','15,0','2:51','tarde','Cânion vermelho, pista cortada na parede e pontes','paredão, terra vermelha'),
('geleira','Geleira','15,9','2:55','noite, neve','Gelo liso, neve soprando e aurora','neve, face de rocha'),
('caverna','Gruta de Cristal','14,1','2:50','noite, úmida','Túnel natural iluminado por cristais. 7 parafusos','face de rocha, pedregulho'),
('tempestade','Olho da Tormenta','15,1','2:57','tarde, chuva','Pista suspensa entre picos, com raios. 6 loopings, 2 parafusos, 1 espiral','face de rocha, pedregulho'),
('ruinas','Ruínas da Mata','14,2','2:53','tarde','Cidade de pedra engolida pela floresta','blocos de arenito, pedra com musgo, rocha aérea'),
('conduto','Conduto Solar','16,0','3:09','noite','Tubo de vidro no espaço. 4 loopings, 6 parafusos e 3 espirais','face de rocha, paredão'),
('fornalha','Fornalha','15,7','2:55','noite, brasas','Lava viva embaixo da pista. 6 loopings e 2 parafusos','terra queimada, rocha escura')]
add('<div class="portais">')
for k,n,km,t,h,d,tx in W:
    a,b=[f'p/{k}-1.jpg',f'p/{k}-2.jpg']
    add(f'<div class="portal"><div class="pt"><h3>{n}</h3><p>{d}.</p><p class="mini"><b>{km} km</b>, volta perfeita calculada em <b>{t}</b>. {h[0].upper()+h[1:]}.<br>Texturas: {tx}.</p></div><div class="pp">{PT[k]}</div><img src="{img(a,900,78)}"><img src="{img(b,900,78)}"></div>')
add('</div>')
h2('Rali da Serra Branca')
p('São 11,5 km de neve com um lago congelado no meio. A estrada tem sulcos fotografados, bancos de neve nas beiras e pinheiros carregados. A neve gruda no carro, a poeira de neve fica acesa contra o sol e os cristais do chão brilham de perto. Volta perfeita calculada, com a aderência do asfalto: 2:33. Na neve o tempo real é maior.')
add(f'<div class="portais"><div class="portal"><div class="pt"><h3>As três etapas</h3><p class="mini"><b>Sol Baixo</b>: fim de tarde, estrada marcada e lago limpo. Índice 230.<br><b>Nevasca</b>: neve forte e pouca visão. Índice 400.<br><b>Aurora</b>: noite, com aurora no céu. Índice 600.</p></div><div class="pp">{PT["nevada"]}</div><img src="{img("p/rali-sol-1.jpg",900,78)}"><img src="{img("p/rali-nevasca-1.jpg",900,78)}"></div></div>')
grade([('p/rali-sol-2.jpg','Sol Baixo'),('p/rali-aurora-1.jpg','Aurora')],'Serra Branca em mais duas vistas.',2)
fim()
# ---------------- 8
cap('Veículos','Cada carroceria nasceu de um modelo livre da biblioteca Objaverse e passou por uma linha automática que limpa, mede, separa em partes, tira as marcas e cria três níveis de detalhe.')
p('São 198 carrocerias de carro e 23 de moto. Com versões de motor e acabamento, viram 300 carros e 60 motos no catálogo. O catálogo completo, com foto de cada carroceria, está no Apêndice A.')
FA={}
for x in C2['todos']:
    if not x['moto']: FA[x['fam']]=FA.get(x['fam'],0)+1
tab(['Tipo','Carros','Tipo','Carros','Tipo','Carros'],(lambda L:[sum([list(L[i+k]) if i+k<len(L) else ['',''] for k in (0,9,18)],[]) for i in range(9)])(sorted(((k,v) for k,v in FA.items()),key=lambda x:-x[1])),larg=[25,8,25,8,26,8])
p('Os anos vão de 1929 a 2029, a potência de 18 a 1.600 cv e o preço de R$ 10 mil a R$ 98 milhões. As motos vão de 125 a 1.868 cc, de 9 a 209 cv, com cinco elétricas. Há dez carros elétricos.')
h2('Como um carro é feito')
ol('**Escolher o modelo** com licença CC BY ou CC0, com autor anotado.','**Limpar** (`auto.py`): tirar chão, estúdio e peças escondidas; virar a frente para o lado certo; acertar o tamanho em metros.','**Achar as partes**: rodas, vidros, pintura, luzes, interior. As rodas saem do corpo para girar e esterçar.','**Tirar marcas** (`marcas.py`, `tira.py`): cobrir logotipo na textura, apagar emblema em relevo e pôr a coroa do jogo e a placa CDA 0V90.','**Traçar a sombra de contato** (`ao.cpp`): raios em cada ponto da malha dizem quanto de luz chega ali. O resultado fica guardado no próprio ponto.','**Reduzir** em três níveis, com limite de erro na lataria.','**Comprimir** com meshoptimizer e gravar em `recursos/real/<código>`.','**Conferir** (`revisa.py`): foto de frente e de trás de todos.')
grade([('f/lod-1.jpg','Como aparece'),('f/lod-2.jpg','A malha de triângulos')],'Os três níveis do mesmo carro, da direita para a esquerda: vitrine e foto; dirigindo; rivais e polícia.',1,w=1600,crop=(.12,.39,.93,.665))
tab(['Nível','Onde é usado','Triângulos: menor','Metade dos modelos até','Maior'],[['0','Garagem, loja, modo foto','19.883','132.935','317.579'],['1','Carro do jogador, dirigindo','12.696','68.383','247.724'],['2','Rivais e polícia','8.940','34.454','250.579']],larg=[9,35,18,22,16])
p('O trânsito usa outra versão, com 35 veículos: de perto, de 7 a 29 mil triângulos; de longe, cerca de 2 a 3 mil, com a cor guardada em cada ponto, sem textura.')
h2('Pintura e materiais do carro')
ul('**Pintura** com verniz por cima, em 11 acabamentos: metálica, sólida, perolada, fosca, acetinada, candy, camaleão, cromada, carbono, alumínio escovado e ferrugem.','**Reflexo vivo**: um cubo de seis fotos do que está em volta, renovado enquanto o carro anda. O céu entra completo; prédios usam a versão de longe.','**Vidro** transparente com interior de verdade nos modelos que têm. Nos outros, o vidro é escuro.','**Freio em brasa**, raios de roda borrados com a velocidade, suspensão que mergulha e inclina, amassado que se acumula em até oito pontos.','**Chuva**: gotas na lataria e no vidro. **Neve e poeira**: grudam no carro.')
h2('Câmera de dentro')
p('Só 99 das carrocerias vieram com interior. Dezenove têm painel bonito e usam o próprio. As outras usam por dentro a cabine de um destes sete carros, escolhida por ano e tipo e pintada na cor do carro do jogador: antigo, anos 90, moderno, luxo, supercarro, elétrico e alto (picape, SUV, jipe). O volante é separado do resto da malha e gira junto com a direção (`cabine.js`).')
grade([('f/cab-antiga.jpg','Cabine antiga'),('f/cab-super.jpg','Cabine de supercarro')],'Duas das cabines emprestadas, na tela do celular.',2)
h2('Motorista, passageiros e pilotos')
p('Quem dirige é uma pessoa inteira, posta na pose certa por cinemática inversa: mãos no volante ou no guidão, pés nos pedais. Nos carros fechados ela fica escondida por padrão, a pedido do Leonardo.')
fim()
# ---------------- 9
PE=json.loads(subprocess.run(['node','-e',"import('/home/claude/coroa/src/dados/pecas.js').then(async p=>{const v=await import('/home/claude/coroa/src/dados/visual.js');const c=await import('/home/claude/coroa/src/dados/carros.js');console.log(JSON.stringify({p:p.PECAS,n:p.NIVEIS,m:p.MULT,ef:p.FATOR,f:p.FAB,c:p.CHASSIS,g:p.NITROS,V:Object.entries(v.VISUAL).map(([k,l])=>[k,l.length]),M:Object.entries(v.VISUALM).map(([k,l])=>[k,l.length]),cat:v.CATS,catm:v.CATSM,mo:Object.values(c.MOTORES).map(m=>m.tipo)}))})"],capture_output=True,text=True).stdout)
json.dump(PE,open(D+'pecas.json','w'))
br=lambda x:f'{x:,.0f}'.replace(',','.')
cap('Oficina','O carro é desmontado até o parafuso. Um carro a combustão tem 118 peças trocáveis; o total, contando elétrico e moto, é 133.')
grade([('f/p-oficina.jpg','Oficina'),('f/p-bloco.jpg','Grupo Bloco'),('f/p-peca.jpg','Uma peça e seus níveis'),('f/p-motor.jpg','Troca de motor')],'Mecânica. Cada peça tem nível, fabricante e preço, que depende do valor do carro.',4,w=620,crop=(.63,0,1,.9))
h2('Níveis de peça')
tab(['Nível']+PE['n'],[['Preço (vezes o básico)']+[str(x).replace('.',',') if x else 'uma chave' for x in PE['m']],['Efeito']+[f'{x*100:.0f}%' for x in PE['ef']]],cl='peq')
p('A peça **Perfeita** não se compra: custa uma chave, ganha nos portais, e rende 135% do que renderia uma peça Protótipo.')
h2('Fabricantes')
tab(['Marca','Preço','Rendimento','Chance de falha'],[[f['nome'],'×'+str(f['preco']).replace('.',','),f"{f['ef']*100:.0f}%",f"{f['falha']*100:.1f}%".replace('.',',')] for f in PE['f']])
h2('Motores')
from collections import Counter
NM={'B':'boxer','L':'em linha','V':'em V','W':'em W','R':'rotativo','E':'elétrico'}
mc=Counter(PE['mo']);tab(['Tipo','Motores']*4,(lambda L:[sum([list(L[i+k*5]) if i+k*5<len(L) else ['',''] for k in range(4)],[]) for i in range(5)])([(('Elétrico' if t=='E' else f'{t} ({NM[t[0]]})'),n) for t,n in sorted(mc.items(),key=lambda x:-x[1])]))
p('São 313 motores, um para cada combinação de marca, tipo e cilindrada do catálogo, mais alguns especiais. Vão de 22 a 3.117 cv. Trocar o motor exige que ele **caiba no cofre**: cada um tem comprimento, largura e altura, e cada carro tem o seu espaço. Motores elétricos auxiliares podem ser somados ao motor a combustão.')
h2('Chassis')
tab(['Chassi','Preço','Peso','O que muda'],[[c['nome'],'R$ '+br(c['preco']),f"{c['kg']:+d} kg".replace('+0 kg','igual').replace('-','−'),c.get('txt','Como saiu da fábrica.')] for c in PE['c']],larg=[22,14,12,52])
h2('Nitro')
tab(['Marca','Força','Duração','Preço','Marca','Força','Duração','Preço'],[sum([[g['nome'],f"+{g['forca']*100:.0f}%",str(g['dur']).replace('.',',')+' s','R$ '+br(g['preco'])] for g in PE['g'][i::6]],[]) for i in range(6)],cl='peq')
h2('Aparência')
grade([('f/p-visual.jpg','Peças visuais'),('f/p-roda.jpg','Rodas'),('f/p-pintura.jpg','Pintura'),('f/p-vinil.jpg','Vinis')],'Personalização.',4,w=620,crop=(.63,0,1,.9))
NV=dict(PE['cat']);NV.update({'vinil':'Vinis','adesivo':'Adesivos','acab':'Acabamentos'});NVM=dict(PE['catm']);NVM.update({'vinil':'Vinis','adesivo':'Adesivos','acab':'Acabamentos'})
p('**Carros:** '+', '.join(f'{NV[k].lower()} ({n})' for k,n in PE['V'])+'.','**Motos:** '+', '.join(f'{NVM[k].lower()} ({n})' for k,n in PE['M'])+'.')
nota('As carrocerias novas, em nível de foto, ainda não mostram aerofólio, para-choque, saia, capô e adesivos comprados. Cor, acabamento, rodas, rebaixamento, neon e película foram feitos para funcionar. As opções continuam no catálogo porque nasceram na geração anterior de carros. É a maior pendência visual.','Limite conhecido')
fim()
# ---------------- 10
cap('Física e dirigibilidade','Há dois simuladores. O da cidade trabalha no chão, com ladeira e salto. O das pistas segue o trilho em três dimensões, inclusive de cabeça para baixo. Os dois calculam 120 passos por segundo.')
h2('Na cidade (`veiculo.js`)')
ul('**Pneu**: a força lateral cresce com o ângulo de deslizamento até um pico e depois cai, numa versão simples da curva de Pacejka.','**Círculo de aderência**: frear ou acelerar forte sobra menos pneu para a curva. É o que faz o carro sair de frente ao frear dentro dela.','**Transferência de peso** entre os eixos ao frear e acelerar.','**Tração** dianteira, traseira ou integral muda para onde vai a força.','**Pressão do ar** aumenta a aderência com a velocidade; **arrasto** limita a velocidade final.','**Volante**: vira menos quanto maior a velocidade, para o jogador não perder o carro num toque. O limite vem da aderência.','**Estabilidade** (Firme, Solta, Só no braço): segura apenas o giro sem controle. Não faz curva sozinha.','**Chão**: molhado tira 16% da aderência, fora do asfalto tira até 15%, freio de mão solta a traseira.','**Moto**: inclina, empina com potência e derruba o piloto numa batida forte.','**Batida**: dois círculos por carro contra a planta real de cada prédio. O carro bate, raspa e gira.')
h2('Nas pistas (`fisica.js` e `trilho.js`)')
p('A pista é uma linha no espaço com um quadro de direção a cada 2 metros: para frente, para o lado e para cima. O peso que segura o carro soma gravidade, curva da pista e pressão do ar, então é a velocidade que cola o carro no teto do looping. O mesmo arquivo calcula a **linha ideal** e o **tempo mínimo teórico**, usado para garantir a duração das corridas.')
h2('Vácuo, foco e nitro')
p('Andar colado atrás de um rival, entre 4 e 24 metros, diminui o arrasto em até 28% e soma até 10% de potência. O foco enche ao passar a menos de um metro de outro carro acima de 86 km/h e ao derrapar.')
fim()
# ---------------- 11
cap('Trânsito, pessoas, polícia e rivais','Quatro inteligências diferentes dividem a rua com o jogador.')
h2('Trânsito')
p('São 35 modelos: hatches, sedãs, SUVs, picapes, vans, táxi, dois ônibus e cinco motos. Cada um segue a faixa, respeita semáforo, freia para o da frente e sai do caminho numa perseguição. Quem está longe gira com poucos triângulos e troca de versão ao se aproximar. No Máximo há 70 em movimento e 120 estacionados; no Extremo, 90 e 160.')
h2('Pessoas')
fig('f/gente-1.jpg','Pedestre de perto. São 33 pessoas da coleção Microsoft Rocketbox, com captura de movimento.',w=1200,crop=(0,.12,1,.95))
p('Cada pessoa tem 20 ossos e até seis animações: duas de andar, uma de correr, duas paradas e uma no celular. A posição dos ossos de todos os quadros fica guardada numa textura, e a placa de vídeo move cada pessoa sozinha. De perto são cerca de 3 mil triângulos; de longe, uns 400. Elas desviam do carro, correm quando se assustam e não atravessam parede.')
h2('Polícia')
grade([('f/policia-4.jpg','Quatro estrelas: cercado'),('f/policia-5.jpg','Cinco estrelas: helicóptero e tanque a caminho')],'Perseguição. A faixa e o giroflex são aplicados por programa em carros da própria garagem.',2)
tab(['Estrelas','Depois de','Quem vem','Extra'],[['1','início','Viatura de bairro, até 2','só uma persegue de perto'],['2','45 s','Patrulha rápida, até 3','rádio avisa por onde vão cortar'],['3','2 min','Força tática, até 4','bloqueio de rua, pregos, tentativa de rodar o carro'],['4','4 min','Interceptadores, até 5','helicóptero com holofote'],['5','7 min','Tropa pesada, até 6','tanque'],['6','12 min','O Corvo, até 6','um hipercarro preto que nunca quebra']],larg=[10,13,32,45])
ul('Cada viatura recebe um **papel**: uma cola atrás, duas fecham os lados e o resto corta caminho pela rua da frente.','Todas usam **antenas**: medem o espaço livre em nove direções e desviam de parede, trânsito e colega antes de bater.','Para **fugir**: ficar 5 segundos fora da vista e esperar a busca esfriar, de 14 a 39 segundos conforme as estrelas.','Prego no pneu tira 38% da aderência e 20% da potência por 14 segundos.','No celular o número de viaturas ao mesmo tempo é limitado a 4, 5 ou 7, conforme o nível gráfico.')
h2('Rivais')
grade([('f/corrida-1.jpg','Largada'),('f/corrida-2.jpg','No meio da corrida')],'Corrida de rua com cinco rivais.',1,w=1300)
p('O rival conhece o caminho, abre na entrada da curva, encosta por dentro e abre na saída. A cada décimo de segundo compara nove posições na largura da pista e fica com a melhor: escolhe o lado livre para ultrapassar, fecha a porta se for agressivo, usa o vácuo e, de vez em quando, freia tarde e espalha. O carro dele é montado com as mesmas peças que o jogador pode comprar.')
fim()
# ---------------- 12
cap('Som','Nenhum motor é gravação. O jogo simula cada explosão, em tempo real.')
h2('O simulador de motor')
ol('Cada cilindro solta um **pulso** no ângulo certo do virabrequim. São 28 ordens de explosão programadas: em linha de 1 a 8 cilindros, V, boxer, W, rotativos, dois tempos, e V8 de virabrequim plano ou cruzado.','O pulso viaja por **canos** de comprimentos diferentes, bate na ponta do escapamento e volta. É essa diferença que faz um V8 embolar e um V12 cantar.','Entram **turbo** com assobio e espirro, compressor, admissão, ruído de diesel, câmbio de corrida, estouro no escape, corte de giro e motor de partida.','Um acerto automático mede o volume de cada motor, para nenhum sair alto demais.')
p('A ficha de cada carro (`motores-som.js`) sai do tipo do motor, da cilindrada, do ano, do nome e das peças. Escapamento, turbo, comando, filtro e módulo comprados mudam o ronco. Motores elétricos usam o zumbido do inversor. O simulador (`motor-dsp.js`) roda num processador de áudio separado do jogo e também no computador, sem abrir o jogo: `node tools/sons.mjs saida.wav <pedaço do nome>`.')
h2('O resto da mesa')
ul('Até **cinco motores** ao mesmo tempo: o seu e os quatro veículos mais perto, com distância, lado e efeito de passagem.','**Eco**: raios medem os prédios dos dois lados e o túnel.','**Pneu e batida**: seis gravações reais, de licença livre (CC0). São os únicos arquivos de áudio do jogo, 0,3 MB.','**Sirene, helicóptero, vento, trovão, nitro, moedas e botões**: criados por osciladores e ruído filtrado.')
nota('Os sons de carro e de moto foram aprovados pelo Leonardo. Não mexer.','Regra')
fim()
