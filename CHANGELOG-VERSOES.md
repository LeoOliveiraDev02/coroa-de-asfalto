# Versões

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
