from base import *
CL=json.load(open(D+'cat2.json'))
# ---------------- 1
cap('O jogo em uma página','Coroa de Asfalto é um jogo de corrida com história, em cidade aberta, feito em português e montado inteiro com ferramentas gratuitas. Roda no Windows e no Android, sem internet depois de instalado.')
p('O jogador é **Nilo Barreto**, taxista do ponto 13 de Nova Piratininga. O irmão dele, Caio, entrou num portal de corrida há nove anos e nunca voltou. A televisão chamou de recorde de audiência. Para achar o irmão, Nilo dirige táxi, corre em rachas, monta um carro peça por peça e atravessa treze portais comandados por treze chefes.',
'Na prática são três jogos no mesmo programa: uma **cidade aberta** de cerca de 10 por 10 km, um conjunto de **13 pistas fantásticas** com loopings e parafusos, e um **rali na neve** com três etapas. Tudo usa os mesmos carros, a mesma oficina e o mesmo dinheiro.')
tab(['O que','Quanto'],[
['Versão descrita aqui','0.14, de 28 de dezembro de 2026'],
['Situação','Parado por tempo indeterminado. A próxima etapa é testar no PC do Leonardo'],
['Cidade','78 × 78 quarteirões de 128 m, 14 bairros, 13 lugares de comércio e história, rio, lago, serra em volta e túneis'],
['Pistas','13 portais de 13,7 a 16,1 km e 1 serra de rali de 11,5 km'],
['Veículos','300 carros de 48 marcas e 60 motos de 14 marcas, todas inventadas, sobre 198 carrocerias de carro e 23 de moto'],
['Oficina','133 peças mecânicas em 9 níveis, 313 motores, 8 chassis, 12 nitros'],
['Aparência','1.228 opções visuais para carro, 884 para moto, 168 cores e 11 acabamentos'],
['Climas','10 na cidade, trocáveis a qualquer momento no Menu mod'],
['História','14 capítulos em quadrinhos com 50 quadros, dois finais e legado para o próximo piloto'],
['Tamanho','3,14 GB no Android, em 3.210 arquivos. O zip do Windows tem 862 MB'],
['Código','Cerca de 1,2 MB de JavaScript próprio em 72 arquivos, mais as ferramentas em Python'],
['Custo','Zero. Ferramentas, modelos, fotos e hospedagem são gratuitos'],
],larg=[24,76])
nota('Este documento conta a história toda, inclusive os finais, no capítulo 3. Quem quiser jogar sem saber pode pular.','Aviso de revelação')
h2('Onde está cada coisa')
tab(['O que','Endereço'],[
['Código','`github.com/LeoOliveiraDev02/coroa-de-asfalto` (público, ramo `main`)'],
['Windows','Página de lançamentos do repositório, etiqueta `windows`, arquivo `coroa-de-asfalto-windows.zip`'],
['Android','Lançamento mais recente, arquivo `coroa-de-asfalto-completo.apk` (0,3 MB; o jogo é baixado na primeira abertura)'],
['Arquivos do jogo','Lançamento `dados`: 45 pacotes em uso, lidos pelo aplicativo'],
['Diário de versões','`CHANGELOG-VERSOES.md`, na raiz do repositório'],
['Como continuar','`ONDE-PARAMOS.txt`, na raiz do repositório'],
],larg=[24,76])
h2('Como ler este documento')
ul('Para **jogar**: capítulos 2 a 9.','Para **mexer na arte**: capítulos 5 a 8 e 13 a 15.','Para **programar**: capítulos 10 a 13 e 16 a 19.','Para **assumir o projeto**: comece pelos capítulos 19 a 22.')
p('Os números vieram do próprio código e dos arquivos da versão 0.14. Quando algo só foi testado em computador sem placa de vídeo, ou não foi medido, o texto diz. As imagens foram feitas com o jogo rodando de verdade, nesse computador de teste, com as texturas em tamanho reduzido por falta de memória.')
fim()
# ---------------- 2
cap('Como se joga','Quem vira, acelera e freia é sempre o jogador. Essa é a regra mais importante do projeto: nenhuma ajuda, nem no nível mais fácil, mexe no volante, no freio ou no acelerador.')
fig('f/menu-titulo.jpg','Tela de título. “Começar” abre a carreira, “Menu mod” abre tudo de graça em um salvamento separado, “Colar código” traz uma carreira de outro aparelho.',w=1400)
h2('Comandos')
tab(['Ação','Teclado','Controle de Xbox','Celular'],[
['Virar','Setas ou A e D','Alavanca esquerda','Volante na tela, setas ou inclinar'],
['Acelerar','Seta para cima ou W','Gatilho direito','Gás'],
['Frear e dar ré','Seta para baixo ou S','Gatilho esquerdo','Freio'],
['Freio de mão','Espaço','A','Mão'],
['Nitro','Shift ou N','B ou X','Nitro'],
['Foco (câmera lenta)','F ou Ctrl','Y','Foco'],
['Trocar a câmera','C','não tem','Câmera'],
['Olhar para trás','B','não tem','não tem'],
['Buzina','H','não tem','não tem'],
['Entrar em um lugar','E','não tem','Botão amarelo que aparece'],
['Voltar à pista','R','não tem','Menu de pausa'],
['Pausa','Esc ou P','não tem','Menu'],
['Tela cheia (Windows)','F11','não tem','não se aplica'],
],larg=[23,25,22,30])
p('O **foco** deixa tudo em câmera lenta por alguns segundos. A barra enche ao passar raspando em outro carro e ao andar de lado. O **nitro** é comprado em garrafas e escolhido antes da corrida.')
h2('Câmeras')
p('O botão Câmera passa por quatro vistas, nesta ordem: atrás, alta, dentro e rente ao chão. O jogo lembra a última escolhida. Arrastar o dedo ou o mouse numa área livre gira a câmera em volta do carro; ela volta sozinha quando o carro anda.')
grade([('f/cam-tras.jpg','Atrás'),('f/cam-alta.jpg','Alta'),('f/cam-dentro.jpg','Dentro, com volante que gira'),('f/cam-capo.jpg','Rente ao chão')],'As quatro câmeras no mesmo lugar da Avenida Paulistana.',2)
h2('O que aparece na tela')
fig('f/hud.jpg','Tela durante o passeio: mapa e nome da rua no alto à esquerda, botões no alto à direita, velocidade, marcha e barra de giro embaixo. Com a polícia atrás, as estrelas aparecem no alto, no meio.',w=1300)
p('O contador de desempenho, ligado em Opções, mostra quadros por segundo, o pior momento dos últimos 4 segundos, a nitidez em uso, o tempo do processador e da placa de vídeo e quem causou o pior quadro: placa, prédios, região ou jogo.')
h2('Modos')
tab(['Modo','O que é'],[
['Carreira','História, dinheiro, garagem e perda de verdade'],
['Rodar pela cidade','Passeio livre dentro da carreira. Nas colunas de luz entra-se nas lojas'],
['Táxi','Levar passageiros. Paga por quilômetro, tem limite de pressa, e cada passageiro novo conta um pedaço da história (são 20)'],
['Corridas','Clandestinas, Corridas da Glória, rali e portais'],
['Menu mod','Todos os veículos, peças, corridas, portais, climas, estrelas de polícia e quadrinhos, sem tocar na carreira'],
['Modo foto','Na pausa: câmera solta, zoom, altura e inclinação. Usa o modelo mais detalhado do carro e soma vários quadros parados'],
['Aposta','Assistir a uma corrida de outros e apostar'],
],larg=[22,78])
grade([('f/menu-mod.jpg','')],'Menu mod: sete abas. As trapaças são nitro sem fim, foco sem fim, motor turbinado, polícia que não aparece sozinha e impossível ser preso.',1,w=1300)
h2('Opções')
tab(['Opção','Escolhas'],[
['Gráficos','Automático, Leve, Equilibrado, Máximo, Extremo (30 quadros por segundo)'],
['Texturas (só Android)','Automático, 4K, 2K, Leves'],
['Motorista em carro fechado','Escondido ou aparece'],
['Contador de FPS','Ligado ou desligado'],
['Reflexo no asfalto molhado','Ligado ou desligado'],
['Controle na tela','Volante, setas, inclinar o celular'],
['Estabilidade','Firme, Solta, Só no braço'],
['Tremor e borrão','Ligados ou desligados'],
['Som','Alto, baixo, mudo'],
['Medir desempenho','Cerca de 30 segundos na cidade; mostra quanto pesa cada parte no aparelho'],
['Carreira','Copiar código, colar código, apagar'],
],larg=[30,70])
fim()
# ---------------- 3
import subprocess as sp
HI=json.loads(sp.run(['node','-e',"import('/home/claude/coroa/src/dados/historia.js').then(h=>console.log(JSON.stringify({c:h.CAPITULOS.map(c=>[c.t,c.meta?.txt,c.q]),t:h.TREZE,f:h.FINAIS,p:h.PASSAGEIROS,h:h.HERDEIROS})))"],capture_output=True,text=True).stdout)
cap('História e personagens','Um taxista, um irmão perdido e uma cidade que assiste. A história é contada em quadrinhos de poucos tons, entre as corridas, e nas conversas dos passageiros do táxi. Este capítulo revela tudo.')
grade([('f/hq-1.jpg','')],'Abertura do capítulo 1, “Ponto 13”. Os quadros são gerados por programa (`tools/quadros.py`), com pontos de retícula e uma paleta de laranja, preto e marfim.',1,w=1300)
p('Os portais são corridas em outros mundos, transmitidas pela TV Coroa. Quem chega abaixo do lugar pedido perde o carro lá dentro, e quem perde o último carro fica junto. Treze pessoas poderosas, a **Mesa**, controlam os portais, e o Rei é Otto Valverde, que já foi taxista do ponto 13.',
'Aos poucos Nilo descobre o truque. Do outro lado o tempo não passa: os anos de quem fica preso escorrem para a cidade, e quem assiste não envelhece. As chaves que deixam uma peça perfeita são vidas que não foram vividas. A última descoberta é sobre ele mesmo: Nilo morreu numa batida na Marginal, há nove anos, e Caio entrou no portal para pagar a volta do irmão.')
h2('Os 14 capítulos')
RS=['A cidade vê mais um piloto ficar no portal. Conhecemos Nilo e o sumiço de Caio.','Jamanta, o mecânico, devolve o Besouro que era de Caio.','Risada explica o racha: quem chega entre os três primeiros leva uma peça. A polícia aparece.','Gil Vitrine, da TV, convida para as Corridas da Glória, que pagam com fama.','Uma passageira diz que ninguém faz aniversário na cidade e deixa uma chave pesada no banco.','Nilo volta de um portal. Na pista, um carro 71, o número de Caio, não aparece na transmissão.','Dentro de um carro ganho há um nome riscado e a palavra SOCORRO.','O Banco Fé tira metade do dinheiro e a TV passa a chamá-lo de farsante.','Dona Áurea conta que criou o primeiro portal e como Otto o transformou.','Madame Cristal mostra de onde vêm as chaves perfeitas.','A delegada Íris propõe derrubar o Capitão Trovão.','O 71 para. É Caio, com a mesma idade, e conta a verdade sobre a batida.','Otto oferece a cadeira e a volta do irmão.','Com o Rei vencido, Nilo escolhe o final.']
tab(['Nº','Capítulo','O que acontece','Meta'],[[i+1,'**'+a+'**',RS[i],b] for i,(a,b,_) in enumerate(HI['c'])],larg=[5,18,42,35])
h2('A Mesa: os treze chefes')
REI={'serra':'Serra da Lua','charco':'Charco dos Antigos','sucata':'Vale da Sucata','sertao':'Sertão','metropole':'Metrópole','mar':'Mar de Pedra','penhasco':'Beira do Penhasco','geleira':'Geleira','caverna':'Gruta de Cristal','tempestade':'Olho da Tormenta','ruinas':'Ruínas da Mata','conduto':'Conduto Solar','fornalha':'Fornalha'}
tab(['Chefe','Quem é','Portal','Índice','Lugar pedido'],[['**'+t['nome']+'**',t['oficio'],REI[t['id']],t['ip'],f"até {t['max']}º"] for t in HI['t']],larg=[23,32,23,10,12])
p('O índice é a força do carro do chefe na primeira passagem. Cada vez que o portal é vencido de novo, os rivais ganham 40 pontos e o lugar pedido passa a ser o primeiro.')
h2('Os dois finais e o fracasso')
ul('**Sentar na cadeira.** Nilo vira o novo Rei, não envelhece mais e procura um rosto conhecido na televisão todos os dias.','**Quebrar o carro.** Nilo joga o carro perfeito contra o portal. Os presos saem aos milhares e a cidade volta a amanhecer. Caio pede um táxi no ponto 13; o banco do motorista está vazio.','**Preso no portal.** Quem perde o último carro fica do outro lado e a carreira termina. Um herdeiro da família começa outra com parte do que sobrou: 8% do dinheiro mais um valor pelo prestígio (até R$ 60 mil), até 2 chaves e as 4 melhores peças do estoque. Os herdeiros são '+', '.join(x.split()[0] for x in HI['h'][:-1])+' e '+HI['h'][-1].split()[0]+'.')
fig('s/hq.jpg','Os 50 quadros da história, na ordem dos arquivos em `recursos/hq`.',w=1800)
fim()
# ---------------- 4
cap('Carreira, dinheiro e risco','O jogo começa com R$ 1.800 e o Besouro do Caio. Tudo que se compra pode ser perdido.')
h2('O caminho do dinheiro')
tab(['Fonte','Como funciona'],[
['Táxi','Bandeirada de R$ 18 mais R$ 46 por quilômetro, com um acréscimo pequeno a cada passageiro já levado. O limite de tempo é de 26 segundos mais 62 por quilômetro'],
['Clandestinas','Cinco por dia, em ponta a ponta, circuito fechado ou arrancada. Pagam aos três primeiros (100%, 45% e 22% do prêmio) e quem fica entre os três escolhe uma peça de um rival que ficou para trás. A polícia pode aparecer, e em 1 de cada 20 há um carro sem placa no grid, mais forte'],
['Corridas da Glória','Três por dia: Prova do Bairro, Grande Prêmio Paulistano e Taça Valverde. Dão prestígio e chance de carro exclusivo (10%, 35% e 100%). Pedem 30, 180 e 900 de prestígio'],
['Rali da Serra Branca','Três etapas, abertas desde o começo. Não põem o carro em risco'],
['Portais','Pagam muito e dão chaves perfeitas. Abaixo do lugar pedido, o carro fica lá dentro'],
['Leilão e troca','Compra de carros apreendidos, troca com seis contatos que mudam de dois em dois dias'],
['Banca do Risada','Apostas em corridas dos outros, assistidas ao vivo'],
],larg=[22,78])
grade([('f/p-hub.jpg','Garagem'),('f/p-corridas.jpg','Clandestinas'),('f/p-portais.jpg','Portais'),('f/p-negocios.jpg','Negócios')],'Painéis da carreira. No computador eles ficam à direita do carro, que gira num lugar fotografado.',4,w=620,crop=(.63,0,1,.74))
h2('Classes e prestígio')
p('O **índice de desempenho** resume potência, peso, aderência e freio em um número. Dele sai a classe do carro.')
tab(['Classe','E','D','C','B','A','S','X'],[['Índice','até 229','230 a 319','320 a 409','410 a 509','510 a 619','620 a 759','760 ou mais']])
tab(['Prestígio','0','60','250','700','1.600','3.200','6.000'],[['Título','Taxista','Corredor de rua','Nome conhecido','Estrela local','Ídolo','Lenda','Rei dos pilotos']])
p('O prestígio também libera peças: o nível Rua Plus pede 20, Esporte 80, Esporte Plus 220, Corrida 600, Corrida Plus 1.300 e Protótipo 2.600.')
h2('Comércio')
grade([('f/p-conc.jpg','Concessionária'),('f/p-leilao.jpg','Leilão do Pátio'),('f/p-mercado.jpg','Beco do Mudo'),('f/p-mesa.jpg','A Mesa')],'Lojas e história. A concessionária vende 214 dos 300 carros; os outros 86 são exclusivos, ganhos em corrida.',4,w=620,crop=(.63,0,1,.74))
ul('**Feirão do Seu Nonô**: 14 usados por dia, entre 42% e 72% do preço, com estado variado.','**Leilão do Pátio** e **BateMartelo.np**: três lotes cada um por dia, com lances de outros compradores.','**Beco do Mudo**: peça sem nota, barata. Só depois de instalada se sabe se rende 15% ou 145%. Quatro em cada dez têm dono procurando, e isso pode trazer a polícia.','**Gás & Glória**: doze marcas de nitro.')
h2('Prisão')
p('Parar com uma viatura a menos de 9 metros fecha as algemas em 3,4 segundos. Na carreira há fiança: no mínimo R$ 600, ou 3,5% do valor do carro mais 2% por estrela. No Menu mod nada se perde.')
h2('Como a carreira é guardada')
p('O salvamento fica no próprio aparelho (`localStorage` no Android, pasta `dados` ao lado do programa no Windows). O Menu mod usa outro espaço. O código que se copia em Opções leva a carreira para outro aparelho. Quem tinha um carro de versão antiga recebe o modelo novo mais parecido, com as mesmas peças.')
fim()
