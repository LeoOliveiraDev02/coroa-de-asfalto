from base import *
import glob
# ---------------- 13
cap('Gráficos: como cada quadro é montado','O motor é o Three.js 0.180 sobre WebGL 2. Quase todo material foi reescrito, e a imagem passa por uma linha de acabamento própria antes de chegar à tela.')
et=[('Lógica','física, rivais, polícia, pedestres'),('Sombra longa','prédios até 460 m, só a cada 50 m andados'),('Sombra fina','carros, gente e prédios perto do jogador'),('Reflexo da lataria','uma das 6 faces do cubo por vez'),('Espelho da rua','só com chão molhado'),('Cena','desenhada menor, com deslocamento de fração de ponto'),('Sombra de canto','oclusão medida na profundidade'),('Brilho, raios e lente','em 1/4 do tamanho'),('Cor de câmera','AgX, contraste, borrão, vinheta'),('Soma de quadros','junta os quadros anteriores no tamanho da tela'),('Realce','nitidez fina, gotas e grão')]
cru('<div class="linha">'+''.join(f'<div class="et"><b>{i+1}</b><span>{a}</span><small>{b}</small></div>' for i,(a,b) in enumerate(et))+'</div>','Ordem do trabalho em cada quadro na cidade, nos níveis Máximo e Extremo.')
h2('Luz e sombra')
ul('**Sol** com direção tirada da foto do céu. O ambiente inteiro ilumina os objetos a partir da mesma foto.','**Sombra fina**: mapa de até 4096 × 4096 pontos, que acompanha o carro. Usa uma lista reduzida de triângulos, feita só para ela (`sombraleve.js`).','**Sombra longa** (`sombralonge.js`): segundo mapa, só de prédios, cobre 460 m. Refeito quando o carro anda 50 m, então quase não custa.','**Sombra de contato** calculada antes, por raios, em cada ponto de carros e prédios.','**Sombra de canto na tela**: escurece junções e frestas, até 90 m.','**Noite**: a luz dos postes no chão é uma conta dentro do material da rua, sem centenas de luzes de verdade. De dia essas contas saem do material.')
h2('Reflexos')
fig('f/molhado-1.jpg','Rua molhada. O chão mostra a cena desenhada de novo, vista de baixo; as poças refletem mais que o asfalto em volta.',w=1400)
ul('**Rua molhada** (`espelho.js`): a rua é desenhada uma segunda vez, de cabeça para baixo e menor. Cada ponto do chão procura a própria altura nessa imagem, então o reflexo fica certo também na ladeira.','**Lataria e vidro**: cubo de 64 a 320 pontos por face, conforme o nível.','**Prédios**: o vidro reflete o céu acima dos prédios da frente, sem desenhar nada a mais.')
h2('Salas atrás das janelas')
grade([('f/loja-1.jpg','De dia'),('f/loja-2.jpg','De noite, chão úmido')],'Vitrine vista de perto. A sala não tem nenhum triângulo.',2)
p('O programa lança um raio pela janela, descobre em que parede de uma caixa imaginária ele bate e lê a cor numa foto panorâmica de um lugar de verdade. Com isso a sala tem profundidade e muda conforme o carro passa. São 48 salas, sorteadas por loja e por janela, e acendem à noite.')
h2('Imagem final')
ul('**Soma de quadros** (`temporal.js`): cada quadro é desenhado menor e com um deslocamento de fração de ponto. Os quadros anteriores são levados para o lugar certo, com movimento próprio para até 12 carros, e somados no tamanho da tela. As bordas ficam lisas sem outro tipo de suavização. As ideias vêm do Snapdragon GSR 2.','**Ampliação simples** no nível Leve: Snapdragon GSR 1, da Qualcomm.','**Cor**: curva AgX, que não estoura a cor nas luzes fortes, e um tom para sombras e outro para luzes em cada clima.','**Brilho**, raios de sol, reflexo de lente, ar tremendo de calor, borrão de velocidade que preserva o carro e exposição que se ajusta sozinha.')
h2('Chão que não repete')
p('Uma foto repetida vira um quadriculado visto de longe. Contra isso, o terreno das pistas usa **ladrilho hexagonal**: cada hexágono pega um pedaço e um giro diferente da foto, e a altura da pedra decide a emenda. Na cidade, ruído, manchas, remendos e trilhas quebram a repetição.')
grade([('f/malha-normal.jpg','O que se vê'),('f/malha-arame.jpg','Os triângulos por baixo')],'A mesma rua com e sem os materiais. O quadro inteiro, com sombra e reflexo, somou 1,31 milhão de triângulos em 436 chamadas de desenho. O chão é uma malha simples: faixas, poças e desgaste são contas do material.',2)
fim()
# ---------------- 14
cap('Texturas','São 2,29 GB de fotos em alta no Android e uma versão leve de cada uma, usada no Windows, na página e no nível Leve. Quase todas são fotos livres do Poly Haven e do ambientCG.')
h2('Os tipos de imagem')
fig('s/anatomia.jpg','As partes de uma textura, na parede de tijolo. A segunda imagem guarda três informações em uma: os canais vermelho e verde dizem para onde a superfície se inclina, e o azul diz o quanto ela é áspera.',w=1700)
tab(['Tipo','Sufixo','O que guarda','Onde aparece'],[
['Cor','`_d`, `_c`','A cor da superfície sem sombra nem brilho','Tudo'],
['Relevo (normal)','`_n`','A inclinação de cada ponto. A luz reage como se houvesse relevo, sem triângulos a mais','Chão, paredes, rocha, vegetação'],
['Relevo + aspereza','`_n`, `_r`','Dois canais de inclinação e um de aspereza na mesma imagem. Nos arquivos antigos, `_r` também marca vidro ou luz','Paredes, calçadas, fachadas, lojas'],
['Recorte (transparência)','`_d` com 4 canais','Onde há folha e onde é vazio','Árvores, capim, letreiros'],
['Panorama','`ceu/`, `dentro`','Uma volta de 360 graus esticada num retângulo','Céus e salas'],
['Foto de prédio','`longe_c`, `longe_w`','As quatro faces de um prédio, e onde entra a cor sorteada','Prédios distantes'],
['Pilha','`kit_d`, `calc`','Várias imagens do mesmo tamanho juntas; o ponto escolhe a camada','Paredes, calçadas, salas'],
['Letreiros','`letreiros`','Todos os letreiros numa folha só','Lojas'],
['Ruído e ondas','`ruido.png`, `ondas`','Manchas aleatórias e ondulação','Névoa, poças, desgaste, água'],
['Neutra','`nuvem`, `nevado`','Formas para fumaça, névoa e neve','Efeitos'],
],larg=[17,16,42,25])
p('Oclusão de contato não usa textura: fica guardada em cada ponto da malha. Metal também não tem mapa próprio nas paredes; nos carros ele vem do modelo original.')
h2('Os dois formatos')
tab(['','WebP (leve)','ASTC (alta)'],[['Onde','Windows, página, nível Leve','Android'],['Como vai para a placa','É aberto pelo navegador e ocupa 4 bytes por ponto','Vai direto, ainda comprimido: 1 byte por ponto em blocos 4×4, 0,64 em 5×5 e 0,44 em 6×6'],['Tamanhos menores','Criados na hora pela placa','Já vêm prontos no arquivo, do maior ao menor'],['Pasta','`recursos/`','`hd/`, com `lista.json` dizendo como ler cada arquivo']],larg=[22,34,44])
nota('Placa de vídeo de computador não lê ASTC. Por isso o Windows usa hoje as texturas leves. Para o PC ter a qualidade em alta é preciso gerar um segundo pacote no formato BC7. É o primeiro passo recomendado para a volta do projeto.','Importante para o PC')
G=json.load(open('/home/claude/hd14/lista.json'));T={}
NG=[('tx/','Chão, rocha e asfalto'),('ceu/','Céus'),('kit_','Paredes dos prédios, cor e relevo'),('vidro','Fachadas de vidro, cor, relevo e janelas acesas'),('calc','Calçadas e pátios, cor e relevo'),('dentro','Salas'),('fachada','Fachadas por conta, cor e relevo'),('loja','Lojas por conta, cor e relevo'),('longe','Prédios de longe, foto e cor sorteada'),('pred/','Letreiros')]
for k,v in G.items():
    g=next(n for a,n in NG if k.startswith(a));t=T.setdefault(g,[0,set(),0,set()]);t[0]+=len(v['f']);t[1].add((v['w'],v['h']));t[2]+=sum(os.path.getsize('/home/claude/hd14/'+f) for f in v['f']);t[3].add(f"{v['b']}×{v['b']}")
h2('O pacote em alta, grupo por grupo')
tab(['Grupo','Imagens','Tamanho em pontos','Bloco ASTC','No disco'],[[k,v[0],' e '.join(f'{a} × {b}' for a,b in sorted(v[1],reverse=True)),' e '.join(sorted(v[3])),f'{v[2]/1e6:.0f} MB'] for k,v in sorted(T.items(),key=lambda x:-x[1][2])]+[['**Total**',f"**{sum(v[0] for v in T.values())}**",'','',f"**{sum(v[2] for v in T.values())/1e6:,.0f} MB**".replace(',','.')]],larg=[36,10,28,13,13],cl='peq')
p('As fachadas e lojas “por conta” são da geração anterior de prédios. Continuam em uso nos lotes onde nenhum modelo por peças cabe.')
h2('Paredes dos prédios')
fig('s/paredes.jpg','As 25 fotos de parede. As que saem em cinza (reboco, tijolo caiado, pastilha branca, porta, chapa) recebem a cor sorteada de cada prédio. Cada foto cobre de 1,1 a 6 metros e se repete.',w=1800,q=82)
h2('Texturas dos carros')
p('Cada carro traz as suas, em `recursos/real/<código>`: `t0_cor`, `t0_nor`, `t0_orm` e assim por diante. O sufixo `orm` junta oclusão, aspereza e metal. São mais de mil imagens WebP. A lataria da maioria usa cor pura e verniz calculado, sem imagem, para a pintura poder ser trocada. As pessoas têm duas imagens cada, em WebP e em ASTC.')
h2('Chão, rocha e natureza')
fig('s/chaos.jpg','Texturas dos portais, do rali e do asfalto. Metade esquerda: cor. Metade direita: relevo.',w=1800,q=82)
fig('s/calcadas.jpg','Os oito pisos da cidade: quatro de calçada e quatro de pátio. O bairro e o quarteirão escolhem.',w=1700)
h2('Céus')
fig('s/ceus.jpg','Os 13 céus, clareados aqui para impressão. Só a metade de cima da foto é guardada. Doze deles têm versão em alta, com 8192 × 2048 pontos.',w=1700)
h2('Salas')
fig('s/salas.jpg','As 48 salas que aparecem atrás de vitrines e janelas.',w=1800)
h2('Vegetação')
fig('s/veg.jpg','Imagens da vegetação dos portais, folhas e cascas.',w=1700)
h2('Letreiros')
fig('s/letreiros.jpg','A folha de letreiros. Nomes inventados, com fontes livres. É gerada por `tools/letreiros.py` a partir de `tools/letreiros-nomes.txt`.',w=1300,cl='peqf')
fim()
# ---------------- 15
cap('Prédios e árvores','A partir da versão 0.14 os prédios são montados por peças, como blocos: parede, moldura, peitoril, grade, sacada, vitrine, porta de enrolar, marquise e cornija.')
fig('f/predio-1.jpg','Prédio antigo do Centro Velho visto da calçada: moldura funda, ar-condicionado, marquise, letreiro e porta de enrolar são geometria de verdade.',w=1400)
K=json.load(open(J+'recursos/kit/kit.json'));NT={'b':'Baixos: sobrados, lojas e galpões','c':'Centro e comerciais médios','e':'Residenciais e brutalistas','t':'Torres'}
tab(['Família','Modelos','Altura','Triângulos de perto','Triângulos à meia distância'],[[NT[t],len(q),f"{min(m['h'] for m in q):.0f} a {max(m['h'] for m in q):.0f} m",f"{min(m['n'][0][1]//3 for m in q):,} a {max(m['n'][0][1]//3 for m in q):,}".replace(',','.'),f"{min(m['n'][1][1]//3 for m in q):,} a {max(m['n'][1][1]//3 for m in q):,}".replace(',','.')] for t in 'bcet' for q in [[m for m in K if m['t']==t]]],larg=[34,11,17,19,19])
grade([('s/kit-a.jpg','Sobrados'),('s/kit-c.jpg','Comerciais à noite')],'Modelos fora do jogo, de perto. As cores são sorteadas por prédio.',2,w=900,crop=(0,0,1,.8))
grade([('s/kit-b.jpg','')],'Parte dos 47 modelos: centro, comerciais, residenciais e torres, fotografados com `tools/kit/foto.py`.',1,w=1500)
h2('Receita de um prédio')
ol('`tools/kit/tipos.py` tem uma receita por família: sobrado, moderna, galpão, centro, comercial, residencial, vidro e brutal. Cada receita recebe largura, fundo, andares e materiais.','`tools/kit/kit.py` monta as faces. Cada ponto da malha leva um número de material (0 a 24 são as fotos; 32 em diante são vidro, letreiro, ferro, toldo e luz).','`tools/kit/pacote.py` traça a sombra de contato e grava `recursos/kit/malhas.bin` e `kit.json`.','`tools/kit/foto.py longe` fotografa as quatro faces de cada prédio para a versão distante.','No jogo, `kit3d.js` desenha **todos os prédios com um único material**. A foto da parede se repete em metros, então fica nítida a qualquer distância.')
h2('Três distâncias')
tab(['Distância no Máximo','O que é desenhado'],[['até 90 m','Modelo completo'],['90 a 200 m','Modelo simples, com as janelas planas'],['depois de 200 m','Caixa com as quatro fotos do próprio prédio e a mesma cor sorteada']],larg=[28,72])
p('A colisão segue a planta real do prédio na altura do carro (`pegada.js`), e não a caixa do terreno. Se nenhum modelo cabe no lote, entra um prédio por conta, com fachada de foto.')
h2('Árvores')
fig('f/arvore-1.jpg','Praça no Jardim Europeu: calçada portuguesa, ipê-rosa, ipê-amarelo e sibipirunas.',w=1400,crop=(0,.38,1,.97))
p('São cinco espécies na cidade: sibipiruna, figueira, ipê-amarelo, ipê-rosa e palmeira. Perto elas são 3D, com galhos e folhas que balançam; depois viram um cartão com a foto da mesma árvore, e a troca é feita ponto a ponto para não dar salto. Galhos e folhas vieram do programa livre EZ-Tree. Nos portais há mais oito tipos de planta, em cartões com relevo, e árvores velhas geradas por conta.')
fim()
# ---------------- 16
cap('Níveis gráficos e desempenho','O nível escolhe quanto desenhar. Dentro dele, o jogo ainda ajusta a nitidez sozinho.')
Q0=[(f'f/q-{n}.jpg',t) for n,t in enumerate(['Leve','Equilibrado','Máximo','Extremo'])]
grade(Q0,'A mesma cena nos quatro níveis, no computador de teste.',2,crop=(0,.1,1,.98))
tab(['Item','Leve','Equilibrado','Máximo','Extremo'],[
['Quadros por segundo, limite','60','60','60','30'],
['Nitidez no celular (pontos por ponto de tela)','0,8 a 1,15','1 a 1,8','1,3 a 2,2','1,5 a 2,75'],
['Nitidez mínima no computador','55%','65%','75%','75%'],
['Sombra fina','1024, até 36 m','2048, até 48 m','2560, até 58 m','4096, até 58 m'],
['Sombra longa dos prédios','não','sim','sim','sim'],
['Soma de quadros','não','sim','sim','sim'],
['Sombra de canto e raios finos','não','não','sim','sim'],
['Reflexo da lataria','desligado','96','160','320'],
['Trânsito andando','26','42','70','90'],
['Carros estacionados','36','70','120','160'],
['Trânsito com modelo completo','8','16','30','44'],
['Pedestres','26','48','90','90'],
['Viaturas ao mesmo tempo','4','5','7','7'],
['Prédio completo até','45 m','70 m','90 m','150 m'],
['Prédio simples até','110 m','160 m','200 m','300 m'],
['Gotas de chuva','1.600','2.600','5.000','5.000'],
['Paredes na versão leve','512','512','1024','1024'],['Paredes e calçadas em alta (Android em 4K)','2048','2048','2048','4096']],larg=[32,17,17,17,17],cl='peq')
h2('Ajuste automático')
p('O jogo lê o tempo que a placa de vídeo e o processador levam em cada quadro. Se a culpa é da placa, baixa a nitidez na medida do atraso. Se é do processador, corta trânsito e reflexo. Quando sobra tempo, sobe de novo.')
h2('O que já foi medido')
tab(['Onde','Versão','Resultado'],[
['POCO F4 GT','0.11','entre 30 e 60 quadros, pior momento 15, com prédios em rosa'],
['POCO F4 GT','0.12','36 quadros, pior momento 15, nitidez de 80%, no pôr do sol'],
['POCO F4 GT','0.13','49 a 51 quadros, pior momento 10 a 12, nitidez de 100%'],
['POCO F4 GT','0.14','não medido'],
['Computador sem placa','0.11 → 0.12','2.878 → 949 ms por quadro (4 lugares)'],
['Computador sem placa','0.12 → 0.13','cerca de 1.420 → 1.240 ms (pôr do sol)'],
['Computador sem placa','0.13 → 0.14','cerca de 1.230 → 1.390 ms (pôr do sol)'],
['Windows sem placa','0.14','abre e roda sem erro; memória de 2,1 GB no Leve e 4,0 GB no Máximo'],
['PC do Leonardo','0.14','não medido. É o próximo teste']],larg=[25,15,60],cl='peq')
p('Os milésimos do computador só servem para comparar uma versão com a outra: sem placa de vídeo, todo o desenho é feito pelo processador. Em 13 segundos dirigindo sem desenhar nada, o pior pedaço da lógica custou 12,7 ms. Os momentos ruins do celular, então, não vinham das regras do jogo.')
h2('O que já foi feito para ficar leve')
p('Objetos iguais saem numa chamada só, e pilhas de texturas evitam trocar de material. Só se desenha o que a câmera vê, do mais perto para o mais longe. A região troca em pedaços pequenos, e as contas de noite saem do material durante o dia. A sombra usa um terço dos triângulos.')
fim()
