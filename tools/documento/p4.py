from base import *
# ---------------- 17
cap('O código, arquivo por arquivo','Não há etapa de compilação: o navegador abre `index.html` e lê os módulos direto. O código é denso, com linhas longas e nomes em português. Cada arquivo começa com um comentário que diz para que serve.')
cru('''<svg viewBox="0 0 1000 430" class="dia" font-family="Saira" font-size="17">
<defs><marker id="s" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#5a4a38"/></marker></defs>
<g fill="#fbf6ea" stroke="#1a1612" stroke-width="2"><rect x="20" y="20" width="200" height="70"/><rect x="400" y="20" width="200" height="70" fill="#d9572b"/><rect x="780" y="20" width="200" height="70"/><rect x="20" y="180" width="200" height="70"/><rect x="270" y="180" width="200" height="70"/><rect x="530" y="180" width="200" height="70"/><rect x="780" y="180" width="200" height="70"/><rect x="145" y="340" width="200" height="70"/><rect x="400" y="340" width="200" height="70"/><rect x="655" y="340" width="200" height="70"/></g>
<g stroke="#5a4a38" stroke-width="2" fill="none" marker-end="url(#s)"><path d="M400 55H222"/><path d="M600 55H778"/><path d="M430 90L140 178"/><path d="M480 90L390 178"/><path d="M530 90L620 178"/><path d="M575 90L860 178"/><path d="M340 250L260 338"/><path d="M400 250L480 338"/><path d="M600 250L530 338"/><path d="M660 250L740 338"/></g>
<g text-anchor="middle" fill="#1a1612"><text x="120" y="50" font-weight="700">telas.js, mod.js</text><text x="120" y="74" font-size="14">páginas e menu mod</text><text x="500" y="50" font-weight="700" fill="#fff">jogo.js</text><text x="500" y="74" font-size="14" fill="#fff">estados, comandos, ajuste</text><text x="880" y="50" font-weight="700">carreira.js</text><text x="880" y="74" font-size="14">dinheiro, prêmios, salvar</text>
<text x="120" y="210" font-weight="700">garagem.js</text><text x="120" y="234" font-size="14">carro parado, cenário</text><text x="370" y="210" font-weight="700">mundo.js</text><text x="370" y="234" font-size="14">a cidade viva</text><text x="630" y="210" font-weight="700">portal.js</text><text x="630" y="234" font-size="14">pista com rivais</text><text x="880" y="210" font-weight="700">audio.js</text><text x="880" y="234" font-size="14">motores e efeitos</text>
<text x="245" y="370" font-weight="700">cidade, gente, policia</text><text x="245" y="394" font-size="14">e mapa, veiculo, quebra</text><text x="500" y="370" font-weight="700">real3d.js, cabine.js</text><text x="500" y="394" font-size="14">carros, motos, painel</text><text x="755" y="370" font-weight="700">src/mundos</text><text x="755" y="394" font-size="14">pistas, materiais, imagem</text></g></svg>''','Quem chama quem. Tudo passa por `jogo.js`, que guarda o estado: título, garagem, cidade, corrida, portal ou quadrinhos.')
def lista(dir,itens): h2(f'<code>{dir}</code>');tab(['Arquivo','O que faz'],[['`'+a+'`',b] for a,b in itens],larg=[25,75],cl='arq')
lista('src/jogo',[('jogo.js','Liga tudo: estados, teclado, toque, controle, medidas da tela, ajuste automático, medição de desempenho'),('mundo.js','A cidade viva: climas, câmera, carro do jogador, corrida, efeitos, ordem do desenho'),('mapa.js','O plano da cidade: ruas, bairros, quarteirões, lotes, altura, colisão, rotas. Só contas'),('cidade.js','Desenha chão, prédios por conta, postes, placas, semáforos e toldos em volta do jogador, em fatias'),('predios3d.js, kit3d.js','Escolhem e desenham os prédios por peças; material único de parede, vidro e sala'),('pegada.js','Planta de cada prédio, para a colisão seguir a parede'),('serra.js','Serra, muretas e túneis na borda do mapa'),('rua.js, rua3d.js','Fios, folhas, pombos e vapor; objetos de calçada'),('quebra.js','O que quebra, voa ou tomba na batida'),('letreiro.js','Letreiros gigantes que desabam'),('arvore3d.js, arvores.js','Árvores com vento; `arvores.js` é a malha empacotada (1,2 MB)'),('veiculo.js','Física de carro e moto na cidade; piloto dos rivais'),('gente.js, gente3d.js','Trânsito, estacionados e pedestres; pessoas com esqueleto na placa de vídeo'),('trafego3d.js','Modelos leves do trânsito'),('policia.js','Estrelas, viaturas, bloqueio, pregos, helicóptero, tanque e Corvo'),('real3d.js','Carros e motos em nível de foto: carrega, monta, pinta, amassa, troca de nível'),('cabine.js','Câmera de dentro: escolhe a cabine, pinta e gira o volante'),('piloto3d.js','Motorista e piloto na pose certa'),('carro3d.js, moto3d.js, corpo3d.js, malhas.js','Gerações anteriores de veículos, feitas por medidas. Ainda dão peças e reserva'),('rodas.js, vinis.js, tinta.js, malha.js','Rodas geradas, vinis em imagem, pintura com verniz, junção de peças em uma malha'),('garagem.js, cenario.js','Carro parado no lugar fotografado, com sol da própria foto e 48 quadros somados'),('foto.js','Modo foto'),('espelho.js','Reflexo da rua molhada'),('sombraleve.js, sombralonge.js','Sombra com menos triângulos; segunda sombra, só de prédios'),('portal.js','Coloca carro de rua, moto e rivais dentro das pistas'),('carreira.js','Regras de dinheiro, prestígio, corridas, leilão, perda e salvamento'),('telas.js, mod.js','Páginas da garagem; menu mod'),('audio.js, som-motor.js, motor-dsp.js, motores-som.js','Mesa de som, ligação dos motores, simulador, ficha de cada motor'),('atalhos.js','Importações curtas usadas pelos testes')])
lista('src/mundos',[('corrida.js','Carrega um mundo, simula o carro na pista e desenha'),('mundos.js','Os treze reinos: clima, terreno, plantas e construções de cada um'),('neve.js','Serra Branca: neve, estrada, lago, pinheiros, brilho dos cristais'),('tracados.js','Peças de cada pista. Gerado por ferramenta, não editar à mão'),('trilho.js','Transforma peças em pista 3D e faz o terreno em volta'),('fisica.js','Pneu, aderência, linha ideal e tempo mínimo'),('obra.js','Kit de construção: postes, muretas, torres, arcos, plantas, rochas'),('materiais.js','Materiais comuns: chão, rocha, água, lava, névoa, vegetação, sombra longa'),('hd.js','Lê o pacote ASTC e decide o tamanho de cada textura'),('clima.js','Céu, chuva, neve, brasas, espelho'),('efeitos.js','Fumaça, faísca, marcas de pneu, linha guia, cubo de reflexo'),('cinema.js','Contorno de luz, fogo do nitro, poeira, água dos pneus, sujeira, bandeiras'),('temporal.js','Soma de quadros'),('final.js','Brilho, raios, lente, cor, borrão e ampliação')])
lista('src/dados',[('carros.js, motos.js, reais.js','Catálogo. `reais.js` é gerado e liga cada modelo à pasta da carroceria'),('pecas.js','Peças, níveis, fabricantes, cofre, chassi, nitro e a conta do desempenho'),('visual.js','Listas de rodas, para-choques, cores, vinis e adesivos'),('historia.js','Capítulos, falas, chefes, finais, passageiros'),('familias.js, lugares.js, cabines.js','Medidas por tipo de carro, onde senta o motorista, painéis bons')])
p('Na raiz: `index.html` (página do jogo), `estilo.css` (interface), `carros.html`, `cidade.html`, `mundo.html` e `quadros.html` (bancadas de teste de cada parte).')
h2('Convenções')
ul('Unidades em metros, segundos e quilos. Eixo y para cima, frente do carro em +z, esquerda em +x.','`U` são os valores que todos os materiais dividem: tempo, chuva, sol, névoa. `Q.fino` liga os detalhes caros.','`vestir()` é a função que injeta pedaços de código nos materiais do Three.js.','`nivel` vai de 0 a 2; `EXT.v` marca o Extremo.','Sorteios importantes usam semente (`sorteDe`), para dar sempre o mesmo resultado.')
fim()
# ---------------- 18
cap('Arquivos e ferramentas','Tudo que o jogo mostra pode ser refeito por programa. As ferramentas ficam em `tools/` e são gratuitas.')
h2('O que há dentro do jogo instalado')
TA=[('hd',350,2291.7,'Texturas em alta, só no Android'),('recursos/real',2155,736.8,'Carros e motos: malhas e texturas'),('recursos/gente',136,28.3,'33 pessoas e capacete'),('recursos/tx',42,20.7,'Chão, rocha e metal, versão leve'),('recursos/kit',194,18.3,'Prédios por peças, paredes e salas leves'),('recursos/cena',6,12.9,'Dois lugares fotografados da garagem'),('recursos/pred',85,8.8,'Fachadas por conta, calçadas, letreiros'),('recursos/trafego',2,6.8,'35 veículos leves do trânsito'),('recursos/md',13,4.5,'Rochas, raízes, tambor, barreira, guindaste, estátua'),('recursos/hq',50,4.2,'Quadrinhos'),('recursos/veg',23,3.3,'Vegetação'),('src',73,2.4,'Código'),('recursos/rua',39,1.8,'Objetos de calçada'),('recursos/ceu',13,1.7,'Céus, versão leve'),('three',8,0.9,'Biblioteca Three.js'),('recursos/som',6,0.3,'Pneu e batida'),('fontes',11,0.1,'Saira e Saira Extra Condensed')]
tab(['Pasta','Arquivos','MB','Conteúdo'],[['`'+a+'`',b,f'{c:,.1f}'.replace(',','X').replace('.',',').replace('X','.'),d] for a,b,c,d in TA],larg=[22,12,12,54])
h2('Formatos próprios')
ul('**Carro** (`recursos/real/<código>/`): `malha.json` descreve partes, rodas, medidas e materiais; `n0.bin`, `n1.bin` e `n2.bin` são os três níveis, comprimidos com meshoptimizer. `chao.webp` é a sombra no chão.','**Prédios** (`recursos/kit/malhas.bin`): 16 bytes por ponto: posição, material, cor sorteada, direção, sombra e coordenada da foto.','**Textura em alta** (`hd/*.bin`): todos os tamanhos em sequência, do maior ao menor. `hd/lista.json` diz largura, altura, bloco e arquivos.','**Pessoas**: malha, 20 ossos e uma textura com a posição de cada osso em cada quadro da animação.')
h2('Ferramentas por assunto')
tab(['Pasta','Principais programas','Para quê'],[
['`tools/real`','`auto.py`, `marcas.py`, `tira.py`, `niveis.py`, `revisa.py`, `volante.py`, `dentro.py`, `trafego.py`, `gera_lista.py`','Linha dos veículos, da limpeza ao catálogo'],
['`tools/kit`','`tipos.py`, `kit.py`, `pacote.py`, `materiais.py`, `foto.py`','Prédios por peças e paredes'],
['`tools/hd`','`baixa.py`, `hd.py`, `v11.py`, `v14.py`, `enxuga.py`','Baixar fotos livres e codificar em ASTC'],
['`tools/gente`','`conv.py`, `gente.py`, `capacete.py`','Pessoas, animação e capacete'],
['`tools/arvores`, `tools/rua`, `tools/ceu`, `tools/rali`','`assa.py`, `rua.py`, `ceu.py`, `estrada.py`, `galhos.py`','Árvores, objetos, céus e neve'],
['`tools/` (raiz)','`letreiros.py`, `calcada.py`, `fachadas2.py`, `lojas.py`, `quadros.py`, `gerar_pistas.mjs`, `creditos.py`, `pagina.py`','Letreiros, pisos, fachadas, quadrinhos, pistas, créditos e página'],
['`tools/` (testes)','`joga.py`, `joga_apk.py`, `medir_fisica.mjs`, `sim_policia.mjs`, `sim_rivais.mjs`, `sons.mjs`','Abrir o jogo por roteiro, medir física, polícia, rivais e som'],
['`tools/pacotes`, `tools/envio`','`pacotes.py`, `publica.sh`, `windows.sh`','Dividir, assinar e publicar']],larg=[23,45,32])
p('Várias ferramentas têm caminhos fixos da máquina onde o jogo foi montado (`/home/claude/...`). Quem for usá-las em outro computador precisa trocar esses caminhos no começo do arquivo.')
fim()
# ---------------- 19
cap('Montar, publicar e atualizar','O mesmo código vira três coisas: o jogo no navegador, o aplicativo Android e o programa do Windows.')
h2('Rodar no computador, para desenvolver')
cod('''git clone https://github.com/LeoOliveiraDev02/coroa-de-asfalto
cd coroa-de-asfalto
npm install
npx http-server . -p 8080
# abrir http://localhost:8080''')
p('Assim o Three.js e as fontes vêm da internet, e o jogo usa as texturas leves. Não há nada para compilar: salvar o arquivo e recarregar a página basta.')
h2('Windows')
p('É o jogo dentro do Electron 64 bits, sem instalar nada. A montagem é feita no GitHub, por um computador Windows gratuito, que ainda abre o jogo, tira foto e mede a memória.')
cod('bash tools/envio/windows.sh sim nota.md      # sim = publicar; nota.md = texto da página')
ul('O resultado vai para a etiqueta `windows`. Ela **nunca** pode virar o lançamento mais recente, porque o link do Android aponta para o mais recente.','A prova (fotos e memória) fica no ramo `janela`, pasta `prova`.','A carreira do jogador fica na pasta `dados`, ao lado do programa. Apagar a pasta do jogo apaga tudo.')
h2('Android')
p('O APK tem 0,3 MB e quase nunca muda. Ele baixa o jogo em pacotes de até 95 MB, confere cada arquivo pela soma sha256 e só aceita uma lista assinada. Ao abrir, pergunta ao GitHub se há versão nova e baixa só o que mudou.')
cru('''<svg viewBox="0 0 1000 190" class="dia" font-family="Saira" font-size="16"><defs><marker id="t" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#5a4a38"/></marker></defs><g fill="#fbf6ea" stroke="#1a1612" stroke-width="2"><rect x="10" y="50" width="170" height="80"/><rect x="215" y="50" width="170" height="80"/><rect x="420" y="50" width="170" height="80"/><rect x="625" y="50" width="170" height="80" fill="#e8b04a"/><rect x="830" y="50" width="160" height="80"/></g><g stroke="#5a4a38" stroke-width="2" marker-end="url(#t)"><path d="M180 90H213"/><path d="M385 90H418"/><path d="M590 90H623"/><path d="M795 90H828"/></g><g text-anchor="middle" fill="#1a1612"><text x="95" y="85" font-weight="700">monta.py --www</text><text x="95" y="108" font-size="13">junta os arquivos</text><text x="300" y="85" font-weight="700">pacotes.py</text><text x="300" y="108" font-size="13">separa o que mudou</text><text x="505" y="85" font-weight="700">publica.sh dados</text><text x="505" y="108" font-size="13">sobe os pacotes</text><text x="710" y="85" font-weight="700">push da lista.txt</text><text x="710" y="108" font-size="13">libera a versão</text><text x="910" y="85" font-weight="700">celular</text><text x="910" y="108" font-size="13">baixa a diferença</text></g></svg>''','Caminho de uma versão nova no Android. O passo em amarelo é o que libera a atualização para os jogadores.')
cod('''HD=<pasta do pacote em alta> python3 android/monta.py <ferramentas> x --www
python3 tools/pacotes/pacotes.py <ferramentas>/obra/www <pasta vazia> 0.15 11 "frase curta"
bash tools/envio/publica.sh dados <pasta>          # esperar o GitHub Actions terminar
git add pacotes/lista.txt && git commit -m "Libera a 0.15" && git push''')
ul('`11` é a menor versão do aplicativo que serve. Só muda quando a pasta `android/` muda.','Nunca fazer o último passo antes de os pacotes estarem no ar.','Nunca apagar o lançamento `dados` nem o `v0.9`.')
nota('As atualizações são assinadas com `android/chave.p12`, e a senha está em `android/chave-senha.txt`. Os dois arquivos **não estão no GitHub**: existem só no zip que o Leonardo guarda. Sem eles ninguém publica atualização para quem já instalou. Passe esses arquivos apenas a alguém de total confiança e nunca os coloque no repositório, que é público.','Chave de assinatura')
nota('O pacote em alta (2,29 GB) também não está no código do repositório. Ele pode ser recuperado dos pacotes publicados no lançamento `dados`, ou refeito com `tools/hd`, em cerca de uma hora com dois núcleos, fora o tempo de baixar as fotos.','Pacote em alta')
h2('Testar sem tela')
cod('''python3 tools/joga.py saida.jpg 4 roteiro.js              # celular
python3 tools/joga.py saida.jpg 2 roteiro.js 1280 720 pc  # computador
node tools/medir_fisica.mjs
node tools/sim_policia.mjs''')
p('`joga.py` abre o jogo num Chrome sem janela e segue um roteiro em JavaScript: entrar na cidade, pôr o carro num lugar, trocar o clima, andar alguns segundos e fotografar. As imagens deste documento foram feitas assim.')
fim()
# ---------------- 20
cap('Regras do projeto e decisões','O que foi combinado durante a construção e deve continuar valendo.')
h2('Regras')
ol('O jogo nunca vira, freia ou acelera pelo jogador.','Corrida perfeita de portal nunca abaixo de 2 minutos e 40 segundos.','Tudo gratuito: ferramentas, modelos, fotos, sons e hospedagem.','Marcas, nomes e logotipos inventados. Nada de emblema verdadeiro.','Perder tudo encerra a carreira e deixa um legado.','Cada versão entra no `CHANGELOG-VERSOES.md` com o que foi feito, antes e depois, grau de evolução e o que ficou pendente. Número que não foi medido não é inventado.','Sons de carro e moto aprovados: não mexer.','Um download só para o jogador.')
h2('Estilo visual da interface')
p('Tinta preta (`#14110f`), marfim, cobre e amarelo de táxi. Letras Saira e Saira Extra Condensed. Faixa xadrez de táxi como assinatura. Cantos retos, sem vidro fosco e sem degradê roxo. Os quadrinhos usam retícula e poucos tons. Este documento segue o mesmo estilo.')
h2('Decisões e por quê')
tab(['Decisão','Motivo'],[['Navegador (Three.js) em vez de Unity ou Unreal','Montagem inteira por código, sem licença, no celular e no PC com os mesmos arquivos'],['Cidade por contas em vez de desenhada','10 × 10 km sem ocupar espaço'],['Modelos livres tratados por programa','300 carros não seriam possíveis à mão'],['Prédios por peças (0.14)','Os modelos prontos ficavam borrados de perto'],['APK mínimo que baixa pacotes (0.10)','O limite de 2 GB por arquivo do GitHub e atualizações pequenas'],['Motorista escondido em carro fechado (0.12)','Aparecia de um jeito estranho pelo vidro'],['Extremo a 30 quadros (0.14)','Mesma troca do modo qualidade dos consoles']],larg=[42,58])
fim()
# ---------------- 21
cap('O que falta e como retomar','O projeto está parado por tempo indeterminado. Este é o ponto exato em que parou.')
h2('Situação em 28 de dezembro de 2026')
ul('Versão 0.14 publicada para Android e Windows, sem erro nos testes automáticos.','No celular do Leonardo (POCO F4 GT) a 0.14 ainda não foi medida. A 0.13 rodava perto de 50 quadros, com quedas a 10 ou 12.','O Leonardo decidiu seguir no PC. Falta testar a versão atual no computador dele.')
h2('Primeiros passos na volta')
ol('Baixar o zip do Windows, extrair e abrir. Entrar na cidade pelo Menu mod, com o contador de FPS ligado.','Testar Leve, Equilibrado, Máximo e Extremo. Anotar quadros, pior momento, cpu, gpu e o culpado que o contador mostra. Anotar também a placa de vídeo e a memória do PC.','Decidir o foco pelo resultado: se a placa sobra, fazer o **pacote BC7** para o PC ter as texturas em alta; se falta, cortar o que o contador apontar.','No PC sem limite de celular, valem sombras maiores, mais trânsito, distância maior de prédio completo e 4K de verdade nas paredes.')
h2('Pendências')
tab(['Assunto','O que falta'],[
['Texturas no PC','Pacote em alta no formato BC7'],
['Desempenho','Medir a 0.14; ficou cerca de 14% mais pesada que a 0.13 no computador de teste'],
['Mapa','Expandir para fora da cidade: floresta, região seca e área rural com estrada de terra para rali'],
['Peças visuais','Aerofólio, para-choque, saia, capô, adesivos e teto pintado nas carrocerias novas'],
['Motos','Passar pela mesma conferência de defeitos dos carros'],
['Cidade','Viadutos; mais modelos de vitrine; nomes próprios nas lojas'],
['Garagem','Mais vagas e a casa do Nilo'],
['Pedestre no farol','À noite, uma pessoa bem na frente do farol aparece branca demais'],
['Créditos dentro do jogo','A lista foi corrigida no repositório (entraram os 12 objetos de rua e saíram os prédios antigos). Entra no jogo na próxima versão'],
['Retrovisor','O espelho de dentro do carro não mostra a rua atrás'],
['Repositório','Falta escolher e colocar um arquivo de licença do código']],larg=[22,78])
h2('Cuidados para quem assumir')
ul('**Formas de carros reais.** As marcas foram trocadas, mas muitas carrocerias lembram modelos verdadeiros. Antes de vender o jogo ou fazer propaganda dele, vale consultar um advogado. Isto não é orientação jurídica.','**Créditos são obrigatórios.** Os modelos CC BY exigem o nome do autor. A lista está no jogo, no repositório e no Apêndice C. Duas obras são CC BY-SA e continuam assim depois de modificadas.','**Repositório público.** Qualquer pessoa vê o que for enviado. A chave de assinatura nunca pode ir para lá.','**Um trabalho pesado por vez.** As ferramentas de textura e malha usam vários gigas de memória.')
fim()
# ---------------- 22
cap('Licenças e origens','Nada foi comprado. Tudo aceita uso comercial, desde que as condições abaixo sejam cumpridas.')
tab(['O que','Origem','Licença'],[
['Motor 3D','Three.js 0.180','MIT'],['Carros, motos, objetos de rua, capacete','Objaverse / Sketchfab, 236 créditos','CC BY 4.0; duas obras são CC BY-SA 4.0'],['Pessoas e movimentos','Microsoft Rocketbox','MIT'],['Fotos de parede, chão, céu e salas','Poly Haven','CC0'],['Algumas paredes e fachadas','ambientCG','CC0'],['Galhos e folhas','EZ-Tree','MIT'],['Pneu e batida','Freesound (seis gravações)','CC0'],['Compressão de malha','meshoptimizer, glTF Transform','MIT'],['Codificação ASTC','astcenc, da Arm','Apache 2.0'],['Ampliação de imagem','Snapdragon GSR 1 e 2, da Qualcomm','BSD de 3 cláusulas'],['Realce final','RCAS do FidelityFX FSR 1, da AMD','MIT'],['Fontes da interface','Saira e Saira Extra Condensed','OFL'],['Letras dos letreiros','Anton, Bebas Neue, Lobster, Archivo Black, Bangers, Titan One, Oswald, Pacifico, Righteous, Alfa Slab One, Staatliches, Permanent Marker','OFL (a última, Apache 2.0)'],['Programa do Windows','Electron','MIT'],['Prédios, letreiros, quadrinhos, pistas, sons de motor, interface','Feitos para este jogo','sem licença definida no repositório']],larg=[31,41,28])
fim()
# ---------------- 23
cap('Como o jogo chegou aqui','Quinze versões em três dias, de 26 a 28 de dezembro de 2026. Antes disso havia um carro de Fórmula 1 feito em código e treze pistas soltas; elas viraram os portais.')
tab(['Versão','Data','O que mudou','Evolução'],[
['0.1','26/12','Cidade aberta, carreira, oficina, polícia, 14 capítulos, 13 portais','grande'],['0.2','26/12','Direção mais lisa, foco, letreiros que desabam','média'],['0.3','26/12','Aplicativo Android e Menu mod','grande'],['0.4','26/12','Prédios com fachada de foto, tela deitada, nitidez','grande'],['0.5','26/12','Reflexo na rua molhada, árvores 3D, suspensão, rua viva','grande'],['0.6','26/12','Pacote de texturas em 4K, salas atrás das janelas, serra e túneis','grande'],['0.6.1','26/12','Tudo num aplicativo só','pequena'],['0.7','27/12','Carros modelados à mão, rali na neve, soma de quadros','grande'],['0.8','28/12','Simulador de motores, modo foto, asfalto com uso','grande no som'],['0.9','28/12','300 carros e 60 motos em nível de foto, pessoas, prédios, 10 climas','grande'],['0.10','28/12','APK de 0,3 MB que baixa e atualiza o jogo','média'],['0.11','28/12','Cidade em 4K, objetos que quebram, polícia e rivais novos, contador','grande'],['0.12','28/12','Fim dos prédios rosa, desenho três vezes mais leve, câmera no dedo','grande em desempenho'],['0.13','28/12','Pôr do sol mais leve, contador com cpu e gpu, versão de Windows','média'],['0.14','28/12','Cidade por peças, câmera de dentro, câmera alta, Extremo','grande']],larg=[9,9,60,22])
p('O diário completo, com antes e depois de cada versão, está em `CHANGELOG-VERSOES.md`.')
fim()
# ---------------- 24
cap('Glossário')
tab(['Termo','O que quer dizer'],[['ASTC','Formato de textura que a placa de vídeo de celular lê sem descompactar'],['BC7','O equivalente do ASTC para placas de computador'],['CC0, CC BY, CC BY-SA','Licenças livres: sem condição; com crédito ao autor; com crédito e mantendo a mesma licença'],['Chamada de desenho','Cada ordem que o jogo dá à placa de vídeo. Muitas chamadas pesam no processador'],['Cinemática inversa','Conta que descobre como dobrar braço e perna para a mão e o pé chegarem a um ponto'],['Cubo de reflexo','Seis fotos do que está em volta do carro, usadas na lataria'],['Instância','Cópia de um objeto desenhada junto com as outras numa chamada só'],['LOD, ou nível de detalhe','Versões do mesmo modelo com menos triângulos, para longe'],['Mapa de sombra','Foto tirada do ponto de vista do sol, para saber o que está na sombra'],['Material, ou shader','Programa que a placa roda para decidir a cor de cada ponto'],['Normal, ou relevo','Direção para onde a superfície aponta. Um mapa de relevo muda essa direção sem mudar a forma'],['Oclusão','Escurecimento natural de cantos e frestas'],['Quadros por segundo (FPS)','Quantas imagens o jogo mostra por segundo'],['Semente','Número que faz um sorteio dar sempre o mesmo resultado'],['Triângulo','A menor peça de um modelo 3D'],['WebGL','A forma de um navegador falar com a placa de vídeo']],larg=[27,73])
fim()
# ---------------- Apêndices
C2=json.load(open(D+'cat2.json'));PE=json.load(open(D+'pecas.json'))
cl=lambda i:'E' if i<230 else 'D' if i<320 else 'C' if i<410 else 'B' if i<510 else 'A' if i<620 else 'S' if i<760 else 'X'
br=lambda x:f'{x:,.0f}'.replace(',','.')
cap('Catálogo de veículos','Primeiro, as 221 carrocerias fotografadas na garagem do jogo. Depois, a lista dos 360 veículos à venda ou exclusivos.',ap='A')
T={x['id']:x for x in C2['todos']}
for m,t in ((False,'Carros: 198 carrocerias'),(True,'Motos: 23 carrocerias')):
    h2(t);add('<div class="cat">'+''.join(f'<div><img src="{img("c/c_"+f["p"]+".jpg",420,74)}"><b>{f["rot"]}</b><small>{T[f["id"]]["ano"]} · {T[f["id"]]["cv"]} cv · classe {cl(T[f["id"]]["ip"])}</small></div>' for f in C2['fotos'] if f['moto']==m)+'</div>')
def lst(L): 
    r=[];a=None
    for x in L:
        if x['marca']!=a: a=x['marca'];r.append(f'<h4>{a}</h4>')
        n=x['rot'][len(a)+1:];r.append(f'<p>{n}{" ★" if x["ex"] else ""}<span>{x["ano"]} · {x["mot"]} · {x["cv"]} cv · {br(x["kg"])} kg · {cl(x["ip"])} · R$ {br(x["preco"])}</span></p>')
    return '<div class="lst">'+''.join(r)+'</div>'
h2('Lista completa dos carros');p('Na ordem: ano, motor, potência, peso, classe de fábrica e preço. A estrela marca os exclusivos, que não são vendidos na concessionária. Motores: L em linha, V em V, B boxer, W em W, R rotativo, E elétrico, com cilindros e litros.')
add(lst([x for x in C2['todos'] if not x['moto']]));h2('Lista completa das motos');add(lst([x for x in C2['todos'] if x['moto']]));fim()
cap('As 133 peças','Agrupadas como na oficina. Entre parênteses, o preço básico, que é multiplicado pelo nível, pelo fabricante e pela força do carro.',ap='B')
G={}
for q in PE['p']: G.setdefault(q['grupo'],[]).append(q)
TI={'c':'só carro a combustão','cm':'','e':'só elétrico','em':'elétrico, carro e moto','a':'só carro','am':'','m':'só moto'}
add('<div class="pec">')
for g,L in G.items(): add(f'<div><h3>{g} ({len(L)})</h3><p>'+'; '.join(q['nome']+f' (R$ {br(q["preco"])}'+(', '+TI[q['tipo']] if TI.get(q['tipo']) else '')+')' for q in L)+'.</p></div>')
add('</div>');fim()
CR=json.load(open(J+'recursos/carros/creditos.json'))
cap('Autores dos modelos','Modelos da biblioteca Objaverse, publicados no Sketchfab. Todos foram modificados: separados em partes, medidos, sem as marcas originais, com níveis de detalhe e sombras refeitos.',ap='C')
GR={}
for c in CR: GR.setdefault(c[4] if len(c)>4 else 'Outros',[]).append(c)
for g,L in GR.items():
    h2(f'{g} ({len(L)})');add('<div class="cred">'+''.join(f'<p><b>{html.escape(c[0])}</b>, de {html.escape(c[1])}. {c[2]}. <a href="{html.escape(c[3])}">{html.escape(re.sub("https://(www.)?","",c[3])[:58])}</a></p>' for c in L)+'</div>')
fim()
