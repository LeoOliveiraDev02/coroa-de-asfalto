# Versões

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

**Grau de evolução:** grande. É um jogo novo; só o motor das pistas e parte dos materiais vieram do projeto anterior.

**Pendente**
- FPS não medido em celular de verdade
- Cidade ainda sem viadutos, túneis e interiores
- Carros gerados por medidas: os detalhes finos de cada modelo podem melhorar
