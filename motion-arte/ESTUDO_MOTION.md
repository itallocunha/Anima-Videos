# Estudo de motion para a sua arte

## 1. O que a sua arte tem (e o que isso pede de animação)

| Característica | Onde aparece | Motion que combina |
|---|---|---|
| Paleta fechada: vermelho puro, preto e creme | todas as peças | **Troca de cor na batida** (fundo e traço invertem a cada batida) e **flash** no impacto. |
| Traço feito à mão, pincel com textura | 34, 36, 37, mascote, ARYIT, AIT | **Write-on** (o traço se desenha como caneta) e **line boil** (o traço treme a 12 fps, cara de animação à mão). |
| Grafismos tribais em faixa vertical | Ilustração 1, 2, 3 e 4 | **Colunas em loop infinito**, cada uma numa velocidade (ótimo fundo de texto). |
| Composições em diagonal, "ruptura" | Colagem diagonal, Ruptura diagonal, Fundo preto com faixa | **Cortinas diagonais** e peças que **deslizam de lados opostos**. |
| Molduras com miolo vazio | Portal orgânico, Moldura fragmentada, Onda vermelha | **Portal**: a câmera sai de dentro do buraco; o miolo vira tela para personagem, texto ou vídeo. |
| Stickers recortados | losangos, Fundo 5 e 6, busto 34 | **Pop com exagero** (entra grande, passa do ponto e volta) e balanço leve. |
| Fundos com padrão vazado | Fundo 2, Fundo 4, Ilustração 10 | **Parallax**: o padrão desliza e gira devagar por cima de uma cor sólida. |
| Personagem | o mascote de olho | **Desenha, quica na batida e estica e encolhe** (squash and stretch). |

## 2. Fórmulas de vídeo viral para esse estilo

1. **Gancho em até 1,5 s.** Logo ou personagem se desenhando, depois um impacto na batida (tremida, separação de cor e flash). Nada parado no primeiro quadro.
2. **Cortar na batida.** A troca de cena, de cor ou de sticker acontece exatamente no tempo da música (aqui, 120 BPM: uma batida a cada 0,5 s).
3. **Ritmo "on twos".** Os movimentos andam em 12 fps dentro de um vídeo de 30 fps. É o que dá a cara artesanal e combina com o seu traço.
4. **Texto curto que bate na tela.** Duas ou três palavras por vez, letras com leve inclinação, como recorte.
5. **Áreas seguras.** Nada importante nos 10% de cima nem nos 20% de baixo da tela.
6. **Final com loop.** A última cena volta para a cor e o ritmo da primeira, para quem assiste rever sem perceber o corte.

## 3. Catálogo do motor (`motor.py`)

| Função | O que faz |
|---|---|
| `desenhar(peça, p)` | Revela o traço seguindo a linha, de 0 a 1. Quando um pedaço termina, a caneta pula para o próximo. |
| `ferver(peça, t)` | Line boil: 3 deformações leves alternando a 12 fps. |
| `colar(tela, peça, x, y, esc, rot, op)` | Coloca qualquer peça com escala, rotação e opacidade. |
| `pop(t, t0)` | Entrada de sticker com exagero. |
| `pisar(t)` | Transforma qualquer movimento em stop-motion. |
| `texto_kin(...)` | Palavra que bate na tela e treme. |
| `mascara_diagonal(p)` | Cortina diagonal para as transições. |
| `tremer`, `rgb_split`, `grao` | Impacto, separação de cor e granulação. |

## 4. O teste (`teste_motion_arte.mp4`, 20 s)

| Tempo | Cena | Técnicas |
|---|---|---|
| 0 a 3 s | Gancho: ARYIT se desenha sobre o labirinto, "ARTE QUE / SE MEXE" | write-on, line boil, parallax, impacto |
| 3 a 7 s | A colagem diagonal entra em duas metades; os grafismos 36 e 37 se desenham na faixa creme | deslize oposto, write-on, texto |
| 7 a 11 s | Três colunas em loop; as cores trocam a cada batida; sticker Fundo 5 | loop, troca de cor na batida, pop |
| 11 a 15 s | A câmera sai de dentro do Portal; o mascote se desenha e quica | portal, squash and stretch |
| 15 a 18 s | Chuva de stickers: losangos, tags e o busto | pop em sequência, balanço |
| 18 a 20 s | Ruptura diagonal, AIT se desenha, "SEGUE PRA MAIS" | deslize, write-on, chamada final |

Toda transição é uma cortina diagonal com borda vermelha, com um "whoosh" e um impacto grave. A trilha (bumbo, caixa, chimbal e baixo) foi sintetizada aqui, para os cortes caírem certinho na batida.

## 5. Próximos passos sugeridos

- **Molde de Reels:** colunas ou portal de fundo, texto do roteiro em blocos que batem na tela e a sua narração. É só trocar o texto e o áudio.
- **Pacote de transições:** exportar cada cortina e cada portal como vídeo com fundo transparente, para usar no CapCut ou no Premiere.
- **Personagem:** com uma folha de expressões do mascote, ele pode falar com a boca sincronizada, como o narrador do LIMIAR.
- **Música real:** detectar as batidas da música escolhida e cortar nelas, em vez do 120 BPM fixo.

---

## 6. Regras fixas a partir de agora

1. **Line art só em fundo branco.** Traço preto ou vermelho nunca vai sobre cor ou padrão. As peças com papel creme passam pelo `branquear()`, que troca o creme por branco puro. Molduras e grafismos coloridos ficam só nas bordas, longe do traço.
2. **Texto nunca escondido.** Todos os textos vão para a camada `Textos`, que é desenhada no fim de cada quadro, depois de cenas, transições, tremidas e filtros. Cada texto fica numa etiqueta sólida (preta ou vermelha), então continua legível sobre qualquer fundo.

## 7. Modelo A v2 (`modelo_a_v2.mp4`, 20 s): o que melhorou na animação

| Antes | Agora |
|---|---|
| A line art aparecia sobre vermelho, preto ou padrões | Fundo branco em todas as cenas com line art |
| Texto colado na cena, podia ficar atrás do portal ou da cortina | Camada de texto por cima de tudo, em etiquetas |
| Write-on sem referência | Ponta de caneta vermelha que corre na frente do traço |
| Impacto só com tremida | Antecipação (encolhe antes) e assentamento (balanço que amortece) |
| Cortina diagonal reta | Pincelada preta de borda áspera |
| Quadro parado entre os impactos | Deriva de câmera leve e contínua |
| Colunas trocando a cor do fundo | Colunas em preto no branco, com um empurrão a cada batida e uma moldura vermelha pulsando |

## 8. Modelo B, "pôster riso" (`modelo_b_riso.mp4`, 15 s): um estudo mais estilizado

| Técnica | Como aparece | Função no motor |
|---|---|---|
| Impressão risográfica | O quadro inteiro é reimpresso em duas tintas, e a vermelha sai desalinhada e treme | `riso()` |
| Retícula (halftone) | O labirinto vira bolinhas vermelhas que crescem na batida; a sombra das letras é em retícula | `meio_tom()` |
| Tipografia gigante com rastro | As letras de "ARTE" sobem com rastro de borrão e saem voando | `palavra_gigante()` |
| Recorte em stop-motion | O mascote vira um adesivo de papel que pula por 3 poses antes de assentar | `recorte()` |
| Espirais desenhadas | Quatro espirais no seu traço se desenham e giram em volta do mascote | `espiral()` |
| Texto vazado | "MOVIMENTO" gigante, preenchido pelas suas colunas de grafismos rolando | `cena_vazado()` |
| Eco (onion skin) | O grafismo 37 passeia deixando cópias vermelhas atrasadas | `cena_eco()` |
| Tinta que se espalha | A tinta preta ou vermelha cobre a tela e recua revelando a próxima cena | `mancha_tinta()` |
| Cartão branco | No final, a logo se desenha num cartão branco sobre as listras | `cena_final()` |

**Para que serve cada modelo:**
- **Modelo A:** vídeos com a sua narração ou o seu roteiro, porque o fundo é limpo e o texto tem destaque.
- **Modelo B:** aberturas, chamadas, anúncios e vídeos de portfólio, quando a ideia é chamar atenção no feed.
