# Versões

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
