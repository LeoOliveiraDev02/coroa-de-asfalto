# Versões

## 0.15 — 29/12/2026 — navegação: rota no mapa, mapa grande da cidade, menus com teclado e controle

**Pedido do Leonardo:** melhorar à vontade, com atenção maior para a navegação, no PC e no celular.

**O que foi feito**
- Rota: tocar num lugar do mapa ou escolher na lista traça o caminho pelas ruas. A linha aparece no mapa grande e no mapinha, com aviso de curva e distância. Só mostra: quem vira e quem freia continua sendo o jogador (`src/jogo/gps.js`)
- Mapa grande da cidade: arrastar, aproximar, marcadores com nome e lista de lugares por distância. Abre com M, Select no controle, pelo mapinha ou pela pausa
- Táxi: a rota vai sozinha até o passageiro e depois até o destino
- Menus: trilho de seções sempre à vista, tela inicial com a próxima corrida sugerida, e o Voltar devolve ao mesmo ponto da lista (`src/jogo/jogo.js`, `telas.js`)
- Teclado e controle em todos os menus: setas, Enter, Esc; direcional, A e B. O foco fica marcado e a dica dos botões aparece no pé da tela (`src/jogo/nav.js`)
- Farol: a pessoa bem na frente do carro não estoura mais em branco à noite (`gente3d.js`, `mundo.js`)

**Antes x Depois**
- Achar um lugar na cidade: mapinha sem caminho -> rota traçada, com aviso de curva
- Menus no PC: mouse -> mouse, teclado ou controle
- Voltar de uma tela: topo da lista -> onde estava
- Pedestre no farol: branco chapado -> cor e volume de volta. A luz alcança o mesmo lugar, com menos força de perto
- Sons, física, corridas, preços e carreira: iguais

**Testes**
- Menus e mapa no PC, no celular em pé e deitado; rota guiada à noite, pausa, corrida de táxi nas duas fases, entrada e saída de loja, corrida (a rota se desliga), teclado e controle simulado. Nenhum erro no console
- Windows: montada, aberta e testada no Leve e no Máximo em Windows de verdade, sem erro. A máquina não tem placa de vídeo: 7 e 4 FPS lá não dizem nada sobre um PC com placa
- FPS em PC com placa e no POCO: não medido

**Grau de evolução:** grande na navegação; pequeno na imagem; nenhum em desempenho.

**Pendente**
- No celular a 0.15 ainda não chega: a lista de atualização é assinada com a chave que está só com o Leonardo
- Leonardo abrir no PC e mandar o print do contador; pacote de texturas BC7 para o PC

## Pausa — 29/12/2026 — projeto parado, documentação completa e créditos corrigidos

**O que foi feito**
- Projeto em pausa por tempo indeterminado, a pedido do Leonardo. Na volta, o alvo é o PC (`ONDE-PARAMOS.txt`)
- Dossiê em PDF, com 88 páginas, feito a partir do código e de fotos do jogo rodando (`tools/documento`)
- Créditos: entraram os 12 objetos de rua (CC BY), que faltavam, e saíram os 37 prédios que não estão mais no jogo (`recursos/carros/creditos.json`, `CREDITOS.md`, `tools/creditos.py`)
- README com os números atuais

**Antes x Depois**
- Documentação: README, diário e notas -> também um dossiê com 24 capítulos e 3 apêndices
- Créditos de modelos: 261, com 37 sobrando e 12 faltando -> 236
- Jogo publicado: igual. A correção dos créditos entra na próxima versão

**Grau de evolução:** nenhum no jogo; médio na documentação.

**Pendente**
- Testar a 0.14 no PC do Leonardo; pacote de texturas BC7 para o PC; pedestre que estoura em branco no farol

## 0.14 — 28/12/2026 — cidade nova em 4K, câmera de dentro de verdade, câmera alta e modo Extremo

**Pedido do Leonardo (POCO F4 GT, 51 FPS com 100% de nitidez na 0.13):** câmera alta como a do print, câmera de dentro com o vidro preto, e gráfico de Xbox Series X e Forza Horizon, com até 2 GB de atualização.

**O que foi feito**
- Prédios: saíram os 38 modelos prontos, borrados de perto. Entraram 47 feitos por peças (`tools/kit`): sobrado, loja, galpão, prédio antigo do centro, comercial com brise, residencial com sacada, torre de vidro e brutalista. Janela com moldura, peitoril, grade e ar-condicionado; vitrine e porta de enrolar; letreiro; toldo; caixa d'água e antena
- Paredes: 25 materiais de fotos 4K que se repetem em metros (reboco, tijolo, pastilha, pedra, concreto), com relevo. Cada prédio ganha a própria cor, igual de perto e de longe
- Vidro: dentro de cada loja e janela há uma sala com foto de verdade e profundidade; de noite ela acende. O vidro reflete o céu acima dos prédios da frente
- Base dos lotes: era um bloco cinza liso; agora é muro de pedra, concreto ou tijolo, com pingadeira e piso de placas
- Sombra: a avenida inteira tem a sombra dos prédios (460 m), e não só os 58 m em volta do carro (`sombralonge.js`)
- Câmera de dentro: dos 199 carros, 99 têm interior no modelo; os outros só têm a casca, com o vidro preto por dentro. Era esse o defeito do print. Agora os 19 com painel mais bonito usam o próprio, e os outros usam uma cabine da mesma época e tipo, pintada na cor do carro. O volante gira (`cabine.js`)
- Câmera alta no botão Câmera, na cidade e nas pistas. O jogo lembra a câmera escolhida
- Velocímetro do celular saiu da frente do carro
- Texturas: salas em 4096, calçadas em 4096, chão e rocha dos portais em 4096, letreiros quase três vezes maiores
- Opções > Gráficos > Extremo: tudo no tamanho cheio, sombra de 4096, reflexo da lataria com o dobro da definição, mais trânsito, travado em 30 quadros por segundo
- O contador diz quem causou o pior quadro: placa, prédios, região ou jogo
- Troca de textura dos prédios enquanto se dirige acabou: era uma das causas de engasgo

**Antes x Depois** (0.13 -> 0.14; computador, sem placa de vídeo, pôr do sol, qualidade Máximo, mesma nitidez, duas medições de cada)
- Tempo por quadro: 1.213 e 1.246 -> 1.384 e 1.402 ms. Ficou cerca de 14% mais pesado, em troca da cidade nova
- Prédios: 38 modelos prontos -> 47 feitos por peças
- Paredes: uma foto esticada por prédio -> 25 materiais em 4K que se repetem em metros
- Sombra dos prédios: 58 m -> 460 m
- Carros com câmera de dentro boa: só os de vidro aberto no modelo -> os 199
- Jogo inteiro: 3,14 GB. Esta atualização baixa 1,51 GB, em 18 pacotes

**Testes**
- Cidade de dia, no pôr do sol, à noite e na chuva, portal, câmera alta, câmera de dentro em seis tipos de carro e modo Extremo, com o pacote em alta, sem erro. No computador de teste as texturas entram reduzidas, por falta de memória: o tamanho cheio só dá para ver no celular
- Engasgo: 13 s dirigindo sem desenhar, e o pior pedaço do jogo custou 12,7 ms. Então os mínimos de 10 a 12 FPS do print não vêm da lógica do jogo; o contador agora diz de onde vêm
- Atualização simulada de verdade: da 0.13 instalada para a 0.14, baixando do GitHub, com os 3.053 arquivos conferidos e o jogo aberto a partir deles
- Windows: montada, aberta e testada no Leve e no Máximo, sem erro (máquina sem placa de vídeo). Lá as texturas continuam sendo as leves
- FPS no POCO: não medido

**Grau de evolução:** grande em gráfico e nas câmeras; em desempenho, um passo atrás de cerca de 14% no computador.

**Pendente**
- Leonardo medir no POCO: Máximo e Extremo, com o contador
- Depois do desempenho aprovado: expandir o mapa

## 0.13 — 28/12/2026 — mais leve no pôr do sol e na sombra, contador com processador e placa, versão de Windows

**Retorno do Leonardo na 0.12 (POCO F4 GT):** "tá melhor", sem prédio rosa no print; 36 FPS, mínimo de 15, com 80% de nitidez, no pôr do sol. Sons de carro e moto aprovados: não mexer.

**O que foi feito**
- Pôr do sol, manhã, neblina e nublado ainda faziam a conta da noite (postes, vitrines no chão, sala atrás de cada janela). Agora só a noite faz (`mundo.js`, `cidade.js`, `predios3d.js`)
- Sombra: usa uma lista menor de triângulos, só para ela (`sombraleve.js`), e carro longe não entra mais. Mapa de sombra de 3072 para 2560 pontos, em 58 m
- Trânsito: o modelo completo vale até 42 m; antes era até 58 m
- Tela final: a imagem ampliada acompanha a nitidez, em vez de ir sempre a 2400×1080
- Ajuste automático: lê o tempo da placa de vídeo. Se a culpa é da placa, baixa a nitidez de uma vez, na medida certa (piso de 1,3 ponto por ponto); se é do processador, corta trânsito e reflexo, sem estragar a imagem
- Contador de FPS mostra cpu e gpu, em milésimos de segundo por quadro
- Versão de Windows portátil (`windows/`), montada e aberta de verdade num Windows do GitHub Actions a cada publicação (`tools/envio/windows.sh`)

**Antes x Depois** (computador, sem placa de vídeo, pôr do sol, mesma nitidez, duas medições de cada)
- Tempo por quadro: 1.392 e 1.451 -> 1.234 e 1.241 ms (cerca de 13% a menos)
- Triângulos na sombra, por quadro: 657 mil -> cerca de 217 mil
- Atualização: 0,3 MB

**Testes**
- Pôr do sol, noite, chuva, dia e portal, sem erro. Sombra leve comparada lado a lado com a completa: não se vê diferença
- O ajuste automático só foi testado em simulação; o ganho no POCO ainda não foi medido
- Windows: abriu, entrou na cidade no Leve e no Máximo, sem erro. A máquina não tem placa de vídeo, então o FPS de lá não vale

**Grau de evolução:** médio em desempenho; grande em alcance, porque agora existe versão de Windows.

**Pendente**
- Leonardo mandar o novo print do contador, com cpu e gpu
- Windows usa as texturas leves: o pacote em 4K é de um formato que o Windows não abre. Dá para fazer um pacote próprio (BC7)
- Depois do desempenho aprovado: expandir o mapa

## 0.12 — 28/12/2026 — sem prédios rosa, desenho três vezes mais leve e câmera no dedo

**Retorno do Leonardo na 0.11 (POCO F4 GT):** entre 30 e 60 FPS, variando muito, com pior momento de 15; prédios rosa ao chegar perto; uma fachada borrada com pedaço faltando; motorista aparecendo de um jeito estranho; falta de girar a câmera.

**O que foi feito**
- Prédio rosa: rosa é a cor que a placa mostra quando a textura chega inválida. A 0.11 gravava os prédios em fatias dentro de uma pilha, e a placa do celular não aceitou. Agora cada prédio sobe inteiro, pelo mesmo caminho do asfalto e das calçadas, que já funcionava. As três primeiras texturas são conferidas; se vierem rosa, o jogo volta sozinho à textura normal (`perto.js`)
- Fachada bugada: era a versão de longe do prédio (uma foto numa caixa) vista de perto, porque os prédios completos só eram refeitos a cada 170 m. Agora é a cada 40 m (`predios3d.js`)
- Desenho mais leve: as quatro luzes de rua e farol saem da conta de dia; parede escondida atrás de outra não é mais desenhada; o reflexo na lataria usa a versão de longe dos prédios; a sala atrás da janela só é calculada de noite ou de perto; saiu a suavização dupla de bordas, que a soma de quadros já faz
- Engasgos: ao mudar de região, a cidade é trocada em pedaços menores (`cidade.js`, `quebra.js`)
- Memória da placa: prédios de 4096 para 3072 (oito por vez), calçadas para 3072 e vitrines para 2048
- Ajuste automático de nitidez reage em cerca de 2 segundos, na medida do atraso. O contador de FPS mostra também a nitidez
- Câmera: arrastar o dedo em área livre da tela gira em volta do carro, na cidade e nas pistas. Volta sozinha quando o carro anda
- Motorista escondido nos carros com teto. Conversível e moto continuam mostrando. Dá para mudar em Opções

**Antes x Depois** (computador, sem placa de vídeo, 4 lugares, duas medições de cada)
- Tempo de desenho por quadro: 2.878 -> 949 ms
- Maior engasgo de um pedaço da troca de região: 19,5 -> entre 4 e 13 ms
- Jogo inteiro: 2,46 -> 2,23 GB. Esta atualização baixa 258 MB

**Testes**
- Dia, noite, perseguição com helicóptero, troca de clima e portal, sem erro. A prova do rosa foi testada com uma textura rosa de propósito
- O defeito do rosa não se repete no computador, então a correção só se confirma no celular. O ganho de FPS no POCO também

**Grau de evolução:** grande em desempenho e correção; a imagem fica igual, sem os defeitos.

**Pendente**
- Leonardo confirmar no POCO: rosa, FPS e pior momento
- Depois da otimização aprovada: expandir o mapa com floresta, região seca e área rural fora da cidade, com estradas de terra e rali
- Conferência das motos

## 0.11 — 28/12/2026 — cidade em 4K, rua que quebra, polícia e rivais mais espertos

**O que foi feito**
- Carros: conferidos um por um em três versões de distância. O Matsu M-Três branco voltou a ter farol (a lente tinha virado plástico branco) e outras 21 carrocerias tiveram textura ou peça consertada. As faixas pretas vinham da versão leve, simplificada demais: ela foi refeita nas 198 carrocerias, com limite de erro na lataria (`tools/real/niveis.py`, `revisa.py`)
- Paredes invisíveis: a colisão de cada prédio agora segue a planta real do modelo na altura do carro, e não a caixa do terreno (`pegada.js`)
- Prédios: 10 modelos tinham perdido pedaços de parede na redução, e duas torres estavam sem o térreo, flutuando. Refeitos. Saiu o bloco cinza que tapava a loja em rua inclinada (`tools/predios/buracos.py`)
- Pedestres não atravessam mais parede: escorregam por ela ou correm rente ao muro (`gente.js`)
- Rua que quebra: lixeira, saco, cone, banco, hidrante (jorra água), quadro de luz, caçamba, paraciclo, bicicleta, orelhão, barraca, ponto de ônibus, poste, semáforo e árvore, cada um com peso, som, cacos e faísca. Poste de concreto, pórtico e passarela continuam firmes (`quebra.js`)
- Polícia: cada viatura tem um papel. Uma cola atrás e tenta rodar o carro pela roda de trás, duas fecham os lados e o resto corta caminho pela rua da frente. Todas desviam de parede, trânsito e colega, freiam para a curva e saem sozinhas quando empacam (`policia.js`)
- Rivais: traçado de corrida de verdade, vácuo, ultrapassagem escolhendo o lado livre, fecham a porta e erram freada de vez em quando (`veiculo.js`)
- Texturas: prédios em 4096 com grão de reboco, concreto e pedra de perto; calçadas em 4096; quatro pisos novos nos pátios, que eram cinza liso (`perto.js`, `tools/hd/v11.py`)
- Otimização: só os 10 prédios mais próximos ficam em 4K na placa de vídeo, trocados em fatias; prédio fora da câmera não é desenhado, e os outros vão do mais perto para o mais longe
- Contador de FPS no alto da tela, com o pior momento dos últimos 4 segundos. Desliga em Opções

**Antes x Depois**
- Parede invisível (sensores lançados em 4 regiões): 332 de 3.048 -> 45 de 3.060
- Foto de cada prédio na placa: 2048 com 1,4 MB -> 4096 com 10 MB. Calçada: 1024 -> 4096
- Viatura empacada na simulação de perseguição: 11 a 20% do tempo -> 1 a 9%
- Rivais, ritmo na simulação: igual (23,6 e 23,7 s por km no carro médio); mudou a disputa, não a velocidade
- Custo do desenho no computador, em 4 lugares: igual ao da 0.10 (média 2.066 -> 2.050 ms por quadro, sem placa de vídeo), com texturas 4 a 16 vezes maiores
- Jogo inteiro: 1,90 -> 2,46 GB. Esta atualização baixa 783 MB

**Testes**
- Cidade de dia, de noite e na chuva, perseguição, corrida, portal, garagem e opções abertos no computador, sem erro
- Não testado em celular: FPS, memória e leitura das texturas 4K novas ficam para o Leonardo confirmar

**Grau de evolução:** grande. Muda a imagem da cidade, a rua passa a reagir e a perseguição fica outra, com o mesmo custo de desenho no computador.

**Pendente**
- FPS no POCO, agora visível na tela
- Motos ainda não passaram pela mesma conferência dos carros
- Peças visuais, adesivos e teto pintado nos carros novos

## 0.10 — 28/12/2026 — aplicativo pequeno que baixa e atualiza o jogo sozinho

**O que foi feito**
- O jogo foi separado do aplicativo. O APK leva só a tela de download; os 2.967 arquivos do jogo ficam em 22 pacotes no GitHub, cada um com menos de 95 MB, e o total deixa de ter o limite de 2 GB (`Pacotes.java`, `tools/pacotes/pacotes.py`)
- Tela de download no estilo do jogo, com porcentagem, velocidade, tempo que falta e pausa. Avisa quando a internet é a do plano do celular e quando falta espaço (`android/app/baixar.html`)
- Quem já tem o APK 0.9 no celular pode apontar para ele: o aplicativo copia de lá o que serve e baixa só o resto
- O download continua de onde parou depois de queda de internet, pausa ou aplicativo fechado, e segue com a tela apagada (`Baixa.java`)
- Cada arquivo é conferido pelo resumo sha256. A lista de arquivos é assinada com a mesma chave do APK, então o aplicativo recusa arquivo trocado por outra pessoa
- Atualização: ao abrir, o jogo pergunta ao GitHub se há versão nova e mostra "Atualizar o jogo" no título, com o tamanho. A versão antiga continua jogável até a nova estar inteira
- Opções novas: Procurar atualização e Conferir arquivos
- Saiu o antigo Pacote HD em 4 zips e o envio do APK em pedaços (`tools/envio/publica.sh` no lugar)

**Antes x Depois**
- APK: 1,90 GB -> 0,3 MB. Arquivos do jogo: 1,89 GB, baixados uma vez
- Atualização pequena de código: baixar 1,90 GB de novo -> baixar só os arquivos que mudaram (nesta versão, 0,1 MB para quem aproveita o APK 0.9)
- Limite de tamanho do jogo: 2 GB -> sem limite no GitHub; vale o espaço do celular

**Testes**
- Servidor que corta a conexão, troca bytes, some com pacote ou ignora pedido parcial: tudo recuperado ou avisado (`tools/pacotes/teste/Prova.java`)
- Download completo dos pacotes publicados no GitHub, com pausa no meio, e cópia a partir do APK 0.9 de verdade: todos os arquivos conferem
- Aplicativo em Android 8, 12 e 14 simulados (`android/teste`). Jogo aberto a partir dos arquivos baixados, sem nada faltando
- Não testado em celular de verdade

**Grau de evolução:** médio. Nada muda na imagem, mas o jogo ganha espaço para crescer e atualizações pequenas.

**Pendente**
- Texturas e modelos mais pesados, agora que cabem
- Peças visuais, adesivos e teto pintado nos carros novos
- Medição de desempenho no POCO

## 0.9 — 28/12/2026 — 300 carros e 60 motos em nível de foto, cidade, pessoas, polícia e clima novos

**O que foi feito**
- Carros e motos: o tratamento aprovado no Volvar e na Yamara foi levado, um por um, a 198 carrocerias de carro e 23 de moto, cada uma com lataria própria, interior, vidros, faróis, rodas e sombra de contato. Com as versões de motor e acabamento são 300 carros e 60 motos. Os antigos saíram do catálogo (`tools/real/auto.py`, `src/dados/reais.js`)
- Quem tinha um carro antigo salvo recebe o modelo novo mais parecido, sem perder peças nem dinheiro (`carreira.js`)
- Marcas de verdade cobertas ou tiradas; onde sobrou o lugar do emblema entrou a coroa do jogo (`tools/real/marcas.py`)
- Cidade: 37 prédios completos no lugar das caixas, salas com profundidade atrás das janelas, calçada portuguesa e mais três pisos, asfalto mais claro e lixeiras, bancos, hidrantes, caçambas, quadros de luz, bicicletas e pontos de ônibus (`predios3d.js`, `cidade.js`, `rua3d.js`)
- Trânsito: 35 veículos iguais aos da garagem, em versão leve, incluindo 5 motos com piloto (`trafego3d.js`)
- Pessoas: 33 pessoas diferentes com captura de movimento, andando, correndo, paradas e no celular. O jogador e os rivais agora têm motorista no banco e, na moto, piloto de capacete com as mãos nas manoplas (`gente3d.js`, `piloto3d.js`)
- Polícia: seis viaturas de verdade, com faixa na porta e giroflex (`policia.js`)
- Clima: de 5 para 10. Entraram dia claro, pôr do sol, anoitecer, neblina e tempestade com raio e trovão; os outros ganharam céu e sol novos. Pingos fazem anéis no chão molhado (`mundo.js`, `clima.js`, `tools/ceu`)
- Conserto: na contagem 3, 2, 1 da corrida de rua o carro andava para trás. Agora fica parado
- Conserto: poste preto que flutuava em algumas ruas (era a pinça de freio dos carros do trânsito fora do lugar)
- Conserto: um quadro a cada quatro pesava bem mais que os outros, por causa do reflexo do ambiente. O reflexo não desenha mais as peças miúdas da rua (`mundo.js`)
- Vistoria de frente e traseira nas 198 carrocerias: mais de 20 ainda tinham emblema ou letreiro de marca de verdade, principalmente atrás. Todos os encontrados saíram da malha ou da foto (`tools/real/tira.py`, `tira.json`, `marcas.py`)
- Conserto: um cupê estava com a porta do carona aberta e fora do centro (`tools/real/porta.py`), e outro carro tinha um pedaço solto a 39 metros de altura
- Trânsito refeito: de perto cada carro usa a própria malha da garagem; de longe, um casco fechado feito por volume. Antes, vários tinham manchas pretas na lataria e chapas faltando ao longe (`tools/real/trafego.py`)
- Janelas de 16 prédios: a sala iluminada agora cai dentro do vidro. Antes aparecia em manchas (`tools/predios/janelas.py`)
- Os modelos da primeira geração saíram também dos arquivos do jogo, 37 MB (`recursos/carros`)
- Página: cada veículo vai num arquivo só, com o nível de detalhe leve, para caber no limite de 256 MB. A versão completa é o APK (`tools/pagina.py`)

**Antes x Depois**
- Carrocerias próprias de carro: 1 -> 198 (as outras dividiam 42 moldes esticados). De moto: 1 -> 23 (dividiam 15)
- Modelos no catálogo: 2.506 -> 360, todos no mesmo nível
- Prédios: só caixas com fachada de foto -> 37 modelos completos; as caixas ficam onde nenhum modelo cabe
- Pessoas: bonecos de poucas peças -> 33 pessoas de corpo inteiro
- Climas: 5 -> 10. Motorista visível: nenhum -> em 115 das 198 carrocerias; nas outras o vidro é escuro
- Cena de corrida com 5 rivais no computador de testes: 1,3 milhão de triângulos e 331 desenhos por quadro
- Quadro do reflexo do ambiente: 780 mil triângulos a mais -> cerca de 370 mil
- Aplicativo: 1,65 GB -> 1,90 GB

**Grau de evolução:** grande em tudo que aparece na tela; pequeno na física e nas regras.

**Conferido:** só no computador, em tela de celular deitado: garagem, lojas, corrida de rua, polícia, portal, rali, os 10 climas e uma carreira criada na 0.8 com 31 veículos (30 trocados pelo modelo mais parecido, peças e dinheiro iguais) e o jogo lendo apenas os arquivos de dentro do APK.

**Pendente:** medir no POCO F4 GT (quadros por segundo, memória e texturas do celular, que o computador não consegue testar); peças visuais, adesivos e teto pintado ainda não aparecem nos carros novos.

## 0.9 prévia — 28/12/2026 — Um carro e uma moto em nível de foto, esperando aprovação

**O que foi feito**
- Volvar S-Noventa e Yamara MT-Zero Nove refeitos a partir de modelos completos, cada um com a própria lataria, sem esticar e sem peça encaixada por cálculo. É o que causava traseira aberta, saia solta e buraco nos carros antigos
- Comparação lado a lado com foto real, no mesmo ângulo
- Carro com interior de verdade atrás de vidro transparente, faróis e lanternas em camadas, freios e emblema próprio. Moto com motor, corrente, radiador, escapamento e descanso
- Sombra de contato calculada por raios em cada ponto da lataria e no chão (`tools/real/ao.cpp`)
- Concessionária e garagem mostram os dois num lugar fotografado, com o sol daquele lugar, e somam 48 quadros parados para limpar a imagem (`src/jogo/cenario.js`)
- Três níveis de detalhe: vitrine e modo foto, dirigindo, e de longe
- Menu mod: seção "Teste: qualidade de foto" com um botão para cada um

**Antes x Depois**
- Carro na vitrine: cerca de 12 mil triângulos -> 570 mil. Dirigindo: 219 mil
- Moto na vitrine: cerca de 33 mil -> 369 mil. Dirigindo: 152 mil
- Lataria: 1 molde dividido por vários modelos -> 1 molde para cada veículo
- Tamanho: 39 MB dos dois veículos e 13 MB dos dois lugares

**Grau de evolução:** grande nos dois veículos; nenhum nos outros, que não foram tocados.

**Conferido:** no computador, em tela de celular deitado: concessionária, garagem, pintura, cidade de dia e com chuva, modo foto e troca com veículos antigos.

**Pendente:** aprovação do Leonardo; medir no celular; peças visuais, adesivos e teto pintado ainda não aparecem nesses dois; pilotos e motoristas seguem simples. Depois da aprovação: cerca de 300 carros e 60 motos, feitos um por um.

## 0.8 — 28/12/2026 — Cada motor com seu ronco, sons reais, modo foto e asfalto com marcas de uso

**O que foi feito**
- Som dos motores: os 4 osciladores deram lugar a um simulador que roda em tempo real no celular (`src/jogo/motor-dsp.js`). Cada cilindro solta seu pulso no ângulo certo, passa por canos de comprimentos diferentes e volta da ponta do escapamento. São 24 tipos de explosão (1 a 16 cilindros, em linha, V, boxer, W, rotativos de 2 e 4, dois tempos, V8 de virabrequim plano e cruzado, V2 de 45 e 90 graus) mais os elétricos
- Ficha de som própria para os 2.506 carros e motos (`motores-som.js`). Turbo com assobio e espirro, compressor, diesel, câmbio de corrida, estouro no escape e motor de partida. Peças compradas mudam o som: escapamento, turbo, válvula de espirro, comando, compressor, filtro, módulo
- Timbre comparado com gravações livres de motores de verdade (F1 V8, Ferrari 360, V8 americano, boxer, dois tempos, Harley) por curva de graves, médios e agudos
- Os quatro veículos mais perto também têm motor próprio, com distância, lado e efeito de passagem (`som-motor.js`)
- O som bate nas paredes: raios medem os prédios dos dois lados e o túnel. A ideia é a que os criadores do Forza Horizon 5 contaram em entrevistas
- Pneu e batida: gravações reais, CC0, no lugar de ruído
- Garagem, concessionária e motos: botão Ligar o motor. Na largada, acelerar gira o motor
- Modo foto na pausa: câmera livre, zoom, altura e inclinação. A foto vai para a galeria
- Asfalto da cidade: trilhas polidas de pneu, óleo no meio da faixa, emendas de piche, riscos de freada e folhas na sarjeta. Verniz dos carros reflete mais

**Antes x Depois**
- Timbres de motor: 1 ronco com 4 osciladores, mudando pelo número de cilindros -> 24 ordens de explosão e uma ficha por modelo
- Carros com motor audível ao mesmo tempo: 1 -> 5
- Pneu e batida: ruído gerado -> 6 gravações reais (0,3 MB)
- Custo do simulador: cada motor usa cerca de 2% de um núcleo no servidor de testes. No celular ainda não foi medido

**Grau de evolução:** grande no som, pequeno no visual.

**Materiais avaliados:** PDF de skills, 11 vídeos e 8 repositórios. Aproveitado: ideias de som, modo foto, medição de volume da skill audio-design. Já estava no jogo: meshoptimizer, agrupamento de desenhos, níveis de detalhe, texturas comprimidas. Só serve para outro motor: Unreal, Terrain3D, Voxel Tools, Material Maker, Godot, Unity.

**Pendente:** ouvir no celular e acertar volumes; medir FPS; pilotos das motos.

## 0.7 — 27/12/2026 — Carros e motos modelados à mão, rali na neve e imagem mais nítida

**O que foi feito**
- Carros e motos: a lataria feita por código deu lugar a 42 carros e 15 motos modelados à mão, de licença livre (CC BY 4.0, biblioteca Objaverse). Cada um é escolhido pelo tipo e pelo ano e ajustado às medidas dos modelos do jogo. Vale para o jogador, rivais, trânsito, polícia, garagem, portais e rali. Pintura, rodas, aerofólios, kits e escapes comprados continuam funcionando (`tools/carros/`, `src/jogo/malhas.js`, `carro3d.js`, `moto3d.js`, `gente.js`, `policia.js`)
- Nitidez: cada imagem agora soma vários quadros seguidos, com movimento próprio para cada carro, em vez de só ampliar uma imagem pequena (`src/mundos/temporal.js`)
- Suavidade: o tempo de cada quadro é arredondado para as trocas da tela e o aplicativo pede 60 trocas por segundo (`jogo.js`, `Jogo.java`)
- Luz: sol mais alto que chega ao asfalto, céu azul de fim de tarde, menos borrão no chão. Serra, Charco, Fornalha e Metrópole deixaram de ser de uma cor só (`mundo.js`, `mundos.js`, `final.js`)
- Rali da Serra Branca: três etapas na neve, com sulcos, bancos de neve, lago congelado e carro que se suja de neve, em Corridas > Rali e no Menu mod (`neve.js`)
- Técnicas de cinema em todos os mapas: contorno de luz contra o sol, reflexo de lente, poeira, água, fogo do nitro que ilumina o carro (`cinema.js`)
- Qualidade automática: celular com placa forte começa na qualidade máxima; se não der conta, o jogo volta sozinho
- Tela de Créditos em Opções; botões do celular mais transparentes

**Antes x Depois** (nível Equilibrado, servidor sem placa de vídeo)
- Lataria: gerada por código -> 57 modelos feitos à mão
- Triângulos por quadro na cidade: 0,99 -> 1,01 milhão
- Processador por quadro: 1,2 -> 1,2 ms
- Mapas: cidade e 13 portais -> cidade, 13 portais e 1 serra de rali com 3 etapas

**Grau de evolução:** grande. É a maior mudança visual desde a passagem para 3D, com o mesmo peso de triângulos no nível Equilibrado.

**Pendente:** medir FPS e memória no celular do Leonardo; pilotos das motos mais detalhados; viadutos.

## 0.6.1 — 26/12/2026 — Tudo num aplicativo só

**O que foi feito**
- APK completo (1,56 GB) com o jogo e o pacote HD dentro, na página de downloads do GitHub
- No APK completo, o menu não pede mais para instalar o pacote HD (`hd.js`, `jogo.js`, `telas.js`, `monta.py`)
- Envio de arquivo grande automatizado em `tools/envio/`

**Antes x Depois**
- Arquivos para baixar: 5 -> 1
- Gráficos e jogabilidade: iguais aos da 0.6

**Grau de evolução:** pequeno. Muda só a forma de baixar e instalar.

**Pendente:** medir FPS e memória no celular do Leonardo.

## 0.6 — 26/12/2026 — Nitidez, pacote HD em 4K e fim do mapa
**O que foi feito**
- Nitidez: medida nas fotos do Leonardo, a 0.5 desenhava entre 1/3 e 2/5 da tela dele. O ajuste automático agora usa o quadro do meio, desfaz a queda quando ela não ajuda e tem piso mais alto (`jogo.js`)
- Acabamento novo (`src/mundos/final.js`): alvo de cor com metade do peso, brilho feito em 1/4 do tamanho e ampliação nítida Snapdragon GSR (Qualcomm, BSD de 3 cláusulas) até a resolução da tela
- Pacote HD, só no aplicativo (`hd.js`, `tools/hd/`, `Jogo.java`): 1,5 GB em ASTC, separado do APK em 4 arquivos (`coroa-hd-1.zip` a `4.zip`) que o jogador escolhe em "Pacote HD", no menu inicial ou em Opções. O jogo usa cada parte que estiver inteira. Texturas 4K do chão e dos 13 portais, céus 8K, 10 fachadas fotográficas com janelas acesas, 48 interiores fotografados atrás das vitrines e janelas, com profundidade. Escolha 4K, 2K ou leves em Opções. Se o aparelho não aguentar, desce sozinho
- Fim do mapa (`serra.js`): serra com mata em volta da cidade, mureta no fim das ruas e túnel em toda avenida. O túnel sai do lado oposto do mapa com a mesma velocidade; quem dirige é o jogador
- Motoboy de perto com moto, piloto e caixa de entrega detalhados (`gente.js`)
- Medir desempenho, em Opções: mostra no próprio aparelho quanto pesa cada parte

**Antes x Depois** (nível Equilibrado, servidor sem placa de vídeo, texturas leves)
- Triângulos por quadro: 1,04 -> 0,99 milhão no seco e 1,37 -> 1,33 no molhado
- Processador por quadro: 1,5 -> 1,2 ms no seco e 1,9 -> 1,0 no molhado
- Piso da nitidez no celular: 0,75 -> 1,0 ponto por ponto de tela, com ampliação até a tela inteira
- Tamanho instalado: 34 MB -> 34 MB do aplicativo + 1,5 GB do pacote HD

**Grau de evolução:** grande. Mudou a nitidez, o material dos prédios e a borda do mapa.

**Testado:** carreira, portais, túneis nos quatro lados e leitura de todas as texturas do pacote decodificadas no servidor. Instalação do pacote testada em simulação de Android 8.1 e 14, com arquivo cortado e nomes suspeitos recusados. **Não testado:** FPS, memória e leitura do ASTC pela placa em celular de verdade.

**Pendente:** resultado da medição no POCO F4 GT; viadutos; carros com mais detalhe por modelo; repositório no GitHub.

## 0.5 — 26/12/2026 — Reflexo de verdade, árvores 3D e animações
**O que foi feito**
- Asfalto molhado reflete a cena inteira (carros, vitrines, letreiros, prédios): a rua é desenhada uma segunda vez, vista de baixo (`espelho.js`). O reflexo acompanha a ladeira, some com chão seco e tem botão em Opções
- Árvores 3D perto da câmera, com tronco, galhos e folhas ao vento: sibipiruna, figueira, ipê-amarelo, ipê-rosa e palmeira (`arvore3d.js`, `tools/arvores/`). Longe, a mesma árvore vira cartão, com troca gradual
- Rodas: no trânsito agora giram e esterçam; em todos os veículos os raios borram com a velocidade; disco fica em brasa em freada forte; pinça aparente no carro do jogador
- Suspensão com mola e amortecedor: roda sobe e desce no piso, carroceria mergulha, inclina e balança
- Interior visto pelos vidros: bancos, volante, painel e motorista, sem peso de malha (`tinta.js`)
- Rua viva (`rua.js`): fios entre postes, folhas e papéis no vento e no rastro do carro, pombos que fogem, vapor nos bueiros
- Corrigido: chuvisco de pontinhos no reflexo dos postes longe do centro do mapa

**Antes x Depois** (mesma rua, nível Equilibrado, servidor sem placa de vídeo)
- Triângulos por quadro: 0,99 milhão -> 1,04 no seco e 1,37 no molhado. Comandos de desenho: 156 -> 158 no seco e 232 no molhado
- Processador por quadro: 1,35 -> 1,5 ms no seco e 1,9 no molhado. Carregar a cidade: 9,0 -> cerca de 10 s

**Grau de evolução:** grande. O chão passou a refletir o que existe na rua e quase tudo em volta ganhou movimento.

**Não testado:** FPS da 0.5 em celular de verdade. A 0.4 rodou liso no POCO F4 GT do Leonardo.

**Pendente:** o mesmo cuidado nos 13 portais; viadutos; mais detalhe próprio por modelo de carro; repositório no GitHub.

## 0.4 — 26/12/2026 — Reforma visual da cidade e tela deitada
**O que foi feito**
- Prédios: 12 fachadas e 16 térreos com relevo, sombra e cômodo aceso, montados de fotos CC0 (`tools/fachadas.py`, `fachadas2.py`, `lojas.py`) e desenhados em lote (`cidade.js`, `texPilha` em `materiais.js`)
- 60 letreiros de loja e 16 letreiros verticais luminosos (`tools/letreiros.py`), toldos
- Rua: asfalto úmido à noite com reflexo de postes, vitrines e letreiros; poças de luz; calçada de mosaico (`tools/calcada.py`)
- Pedestres refeitos: joelho e cotovelo, roupa, cabelo, boné, mochila, saia e sacola (`gente.js`)
- Trânsito de perto usa a carroceria completa (farol, grade, placa, roda); sombra de contato em todos os veículos
- Nitidez automática corrigida: em tela de 60 Hz ela nunca subia. Agora sobe por degraus, recua se o ritmo cair e lembra o valor (`jogo.js`)
- Tela deitada por padrão no aplicativo e painel ajustado; câmera sobe quando há veículo na frente dela

**Antes x Depois** (mesma rua, nível Equilibrado, servidor sem placa de vídeo)
- Triângulos por quadro: 606 mil -> cerca de 1 milhão. Comandos de desenho: 128 -> 150
- Processador por quadro: 1,0 -> 1,2 ms. Carregar a cidade: 6,7 -> 9,3 s
- Limite de nitidez no celular: 1,25 -> 2 pontos por ponto de tela

**Grau de evolução:** grande. A cidade deixou de ser caixas com retângulos.

**Não testado:** FPS desta versão em celular de verdade.

**Pendente:** o mesmo cuidado nos 13 portais e no carro do jogador; viadutos; repositório no GitHub.

## 0.3 — 26/12/2026 — Aplicativo Android e menu mod
**O que foi feito**
- Aplicativo Android (`android/`): jogo, Three.js e fontes dentro do APK, tela cheia, botão voltar, escolha da posição da tela e código da carreira copiado pelo sistema. Montado por `android/monta.py`, sem Android Studio
- Menu mod (`src/jogo/mod.js`) com salvamento separado: catálogo inteiro com exclusivos, peças no máximo, visual sorteado, corrida sob medida, 13 portais, início na cidade com lugar, clima e estrelas, 14 capítulos e 3 epílogos, cinco trapaças
- Botão Mod na rua: polícia de 0 a 6 estrelas, clima, viagem rápida e trapaças durante a corrida
- Carro entalado: dica da ré e botão Voltar à pista ou Voltar à rua (`jogo.js`)
- Testes: `tools/joga_apk.py` joga lendo só o que está dentro do APK

**Antes x Depois**
- Antes: só no navegador, com internet para buscar biblioteca e fontes. Depois: instala no celular e não pede nenhum arquivo de fora
- Antes: portais só no capítulo 5 e finais só no 14. Depois: tudo aberto pelo menu mod, sem tocar na carreira
- Antes: quem batia de frente numa árvore ficava parado sem aviso. Depois: dica após 1,2 s e botão após 3,5 s

**Grau de evolução:** grande. O jogo virou aplicativo e tudo o que existe nele ficou acessível.

**Testado:** código Android simulado nas versões 8, 12 e 14 (Robolectric) e jogo rodando com os arquivos do APK no Chrome. **Não testado:** instalação e FPS em aparelho de verdade.

**Pendente:** FPS em celular; viadutos; repositório no GitHub.

## 0.2 — 26/12/2026 — Fluidez, Foco e letreiros
**O que foi feito**
- Cidade refeita em fatias de até 1,6 ms por quadro (`cidade.js`) e viaturas, helicóptero e tanque montados na tela de carregamento (`policia.js`, `mundo.js`)
- Física sem sobra de tempo entre quadros, na cidade e nos portais: o cenário deixa de tremer em relação ao carro
- Foco: segura o botão e o mundo desacelera; finas e drift recarregam (`mundo.js`, `jogo.js`)
- Letreiros gigantes que desabam sobre a polícia (`letreiro.js`), marcados no mapa durante a fuga
- Passarelas e pórticos com o nome do próximo bairro sobre as avenidas (`cidade.js`)
- Asfalto mais claro sob os postes à noite

**Antes x Depois** (medido no servidor, sem placa de vídeo, nível Equilibrado)
- Troca de região da cidade: pior quadro de 31 ms antes, 4 ms depois
- Criar uma viatura: 40 ms no meio da corrida antes, 0,1 ms depois
- A tela de carregamento ganhou cerca de 1,4 s para preparar tudo

**Grau de evolução:** médio. Mesma estrutura, com direção mais lisa e duas mecânicas novas de fuga.

**Pendente:** FPS em celular de verdade; viadutos; repositório no GitHub.

## 0.1 — 26/12/2026 — Primeira versão jogável
**O que foi feito**
- Gerador de carrocerias e motos por medidas (`src/jogo/corpo3d.js`, `carro3d.js`, `moto3d.js`) com 1.384 carros e 1.122 motos
- Oficina peça por peça, troca de motor com medidas de cofre, chassi, conjunto elétrico e diagnóstico (`src/dados/pecas.js`)
- Cidade de 10 × 10 km (`mapa.js`, `cidade.js`), física de carro e moto (`veiculo.js`), trânsito e pedestres (`gente.js`), polícia (`policia.js`)
- Corridas de rua, portais com os 13 reinos do projeto anterior, táxi, leilão, negociação, apostas, nitro e legado (`carreira.js`, `jogo.js`, `telas.js`)
- 14 capítulos em quadrinhos desenhados em código (`quadros.html`, `recursos/hq`)

**Antes x Depois**
- Antes: um carro de Fórmula 1 em 13 pistas soltas, sem história nem progresso
- Depois: cidade aberta, carreira completa com começo, meio e dois finais, e as 13 pistas viraram portais

**Refinos feitos nesta versão**
1. Visual: letreiros com nome, copas de árvore sem corte reto, para-choques com emenda, Besouro refeito, luz de explosão corrigida
2. Sensação de velocidade: riscos de vento, vácuo atrás do rival, finas e drift que valem dinheiro, só desenha o trânsito que aparece na câmera
3. Justiça e acabamento: rival atrasado não ganha mais velocidade escondida, tempos corretos no portal, telas ajustadas no computador

**Medido em teste automático**
- Portais: corridas completas em 7 dos 13 reinos com carro e moto; a chegada mais rápida entre rivais foi 3:11, acima do mínimo de 2:40
- Física: 0 a 100 de 4,1 s no Horizonte R34 e 11,6 s no Besouro
- Contas do jogo (sem desenho): cerca de 20 ms por segundo de corrida neste servidor

**Grau de evolução:** grande. É um jogo novo; só o motor das pistas e parte dos materiais vieram do projeto anterior.

**Pendente**
- FPS não medido em celular de verdade; no modo Automático o jogo corta reflexo, trânsito e sombra se ficar lento
- Repositório no GitHub ainda não criado: a conexão desta conversa não tem permissão para criar repositórios
- Cidade ainda sem viadutos, túneis e interiores
- Carros gerados por medidas: os detalhes finos de cada modelo podem melhorar
