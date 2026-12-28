# Coroa de Asfalto — o Reino da Corrida

Jogo de corrida com história, em cidade aberta, que roda no navegador (celular e computador). Tudo é feito em código com Three.js: cidade, carros, motos, som e quadrinhos.

## Baixar

**[coroa-de-asfalto-completo.apk](https://github.com/LeoOliveiraDev02/coroa-de-asfalto/releases/latest/download/coroa-de-asfalto-completo.apk)** (Android 8 ou mais novo, 0,3 MB). Instale por cima da versão antiga para manter o progresso. Na primeira vez o aplicativo baixa os arquivos do jogo, 1,9 GB; quem ainda tem o APK 0.9 no celular pode usar o que está dentro dele. Depois roda sem internet e cada atualização baixa só o que mudou.

**[coroa-de-asfalto-windows.zip](https://github.com/LeoOliveiraDev02/coroa-de-asfalto/releases/download/windows/coroa-de-asfalto-windows.zip)** (Windows 10 ou 11, 64 bits). Extraia a pasta e abra o "Coroa de Asfalto.exe". Não instala nada; tudo que é salvo fica na pasta do jogo.

## Rodar

```
npm install
npx http-server . -p 8080
```

Abra `http://localhost:8080`. O jogo busca o Three.js 0.180 no jsDelivr e as fontes no Google Fonts.

## Aplicativo Android

`python3 android/monta.py <pasta das ferramentas> <saida.apk>` monta o APK, e `tools/pacotes/pacotes.py` divide os arquivos do jogo em pacotes. As ferramentas, todas livres, estão listadas no começo do script.

## Menu mod

Na tela de título. Abre todos os veículos, peças, corridas, portais e quadrinhos em um salvamento separado da carreira.

## O que tem

- Cidade de cerca de 10 × 10 km com 14 bairros, trânsito, pedestres que desviam, semáforos e rio
- 1.384 carros (50 marcas) e 1.122 motos (29 marcas), todos com nomes inventados
- 133 peças mecânicas com 7 níveis, 8 fabricantes e a peça perfeita; 252 motores; 8 chassis
- Mais de 1.200 opções visuais para carro e mais de 800 para moto
- Corridas clandestinas, Corridas da Glória e 13 portais de tudo ou nada
- Polícia com seis estrelas: bloqueio, pregos, helicóptero, tanque e o Corvo
- Táxi, leilão, troca de carro, mercado escondido, nitro, apostas
- 14 capítulos em quadrinhos, dois finais e legado para o próximo piloto

## Comandos

| Ação | Computador | Celular |
|---|---|---|
| Virar | Setas ou A e D | Volante na tela, setas ou inclinar |
| Acelerar e frear | Setas ou W e S | Gás e Freio |
| Freio de mão | Espaço | Mão |
| Nitro | Shift ou N | Nitro |
| Foco (câmera lenta) | F ou Ctrl | Foco |
| Câmera, voltar à rua, menu | C, R, Esc | Botões no topo |
| Entrar em um lugar, buzina, olhar para trás | E, H, B | Botão amarelo |

Também aceita controle de videogame.

## Registro

O que mudou em cada versão está em `CHANGELOG-VERSOES.md`; onde o projeto parou e como montar, em `ONDE-PARAMOS.txt`.

## Pastas

- `src/dados`: carros, motos, peças, visual, famílias e história
- `src/jogo`: cidade, física, polícia, trânsito, carreira, telas
- `src/mundos`: os 13 reinos dos portais
- `recursos`: texturas, céus, modelos e quadrinhos (créditos em `recursos/CREDITOS.md`)
- `tools`: scripts de teste, medição e desenho dos quadrinhos
