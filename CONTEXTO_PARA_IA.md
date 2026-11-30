# Contexto para outra IA: canal LIMIAR, animações e motion

Cole este arquivo no começo de um chat novo (ou anexe o repositório) para a IA continuar o trabalho com as mesmas regras, o mesmo narrador e as mesmas técnicas.

---

## 1. Regras fixas (valem para tudo)

### Canal LIMIAR (terror)
- **Toda vez que gerar um vídeo**, entregar também:
  - **legenda de post** viral, que provoque comentários;
  - **capa viral** no modelo "NÃO ABRA ESSA PORTA": título grande em fonte condensada (Anton), textura gasta, linhas vermelhas, uma faixa pequena (kicker) com sombra, sobre os fundos do canal; versão 1080x1920 e, para vídeo longo, 1280x720.
- **Sem travessões** nos roteiros.
- **Sem gore**: o medo vem do que não é dito (cadeira vazia, frase interrompida, copo que se move).
- **O jogo do copo nunca aparece como instrução** de como jogar.
- **Sem rostos reais**, sem celebridades, sem personagens, logos ou roteiros de terceiros.
- Casos fictícios terminam com a cartela: "Obra de ficção. Nomes e fatos inventados. Não reproduza o jogo."

### Animação da arte autoral (vermelho, preto e branco, line art tribal)
- **Line art só em fundo branco.** Traço preto ou vermelho nunca vai sobre cor ou padrão; o creme do papel vira branco puro.
- **Texto nunca escondido**: todos os textos ficam numa camada desenhada por último, em etiquetas sólidas (pretas ou vermelhas).

### Vídeos verticais em geral
- 1080x1920, áreas seguras: nada importante nos 10% de cima nem nos 20% de baixo.
- Legendas em blocos de 1 a 3 palavras, maiúsculas grossas com contorno e sombra, palavras-chave em cor de destaque, entrada com "pop" (90% → 100%).
- Áudio final em −14 LUFS para Reels/TikTok (episódios longos em −16).

---

## 2. O narrador do LIMIAR

- **Quem é:** o narrador de uma organização que investiga casos que a polícia arquivou. Sempre se apresenta com "Eu sou do LIMIAR." Nunca diz o nome. Fala como quem lê um relatório: frio, calmo, ironia discreta.
- **Aparência:** ver `narrador/folha_expressoes_narrador.webp` (folha 4x3 com 12 expressões):
  - silhueta totalmente preta, textura de carvão, contorno vermelho fino;
  - chapéu de aba muito larga e reta, copa baixa;
  - pescoço longo, ombros largos e pontudos como um sobretudo de gola alta;
  - olhos: dois pontos vermelhos; boca: linha branca fina, ou dentes brancos pontudos quando sorri.
- **Células da folha (ordem de leitura):** 0 sorriso largo, 1 neutro, 2 sorriso pequeno, 3 boca aberta, 4 boca em "O", 5 malícia, 6 sorriso, 7 raiva, 8 risada (olhos ^^), 9 neutro 2, 10 calmo (olhos fechados), 11 cabeça inclinada.
- **Como foi animado (rig em Python):**
  - todas as células alinhadas ao busto neutro; olhos e boca de cada célula viram camadas coladas no rosto neutro, então corpo e chapéu não "pulam";
  - fala com as bocas na ordem `[1, 2, 4, 3]` (fechada → aberta) seguindo o volume da voz;
  - piscadas, balanço de respiração e olhar `frente`, `lado` (dx 6, dy 1, inclinação −2,2°) e `baixo` (dx 2, dy 6, −1°);
  - modos de tamanho: pequeno no canto esquerdo (episódios longos), médio, cheio (reels) e fora.
- **Luzes de fundo usadas nas aparições:** corredor azul, corredor vermelho, porta com luz vermelha, fundo branco só com a silhueta e os olhos acesos, fundo preto de gravação (REC).

### Voz do narrador
- **Principal:** Edge TTS `pt-BR-AntonioNeural`, velocidade +0% (ou −6%), tom −10Hz.
- **Reserva offline:** Kokoro `pm_santa`, velocidade 1,06 a 1,08 (usada quando o Edge está bloqueado).
- **Tratamento "arquivista"** (FFmpeg, depois da voz):
```
aresample=44100,asetrate=44100*0.95,aresample=44100,atempo=1/0.95,highpass=f=95,lowpass=f=9500,
equalizer=f=150:t=q:w=1:g=2.5,equalizer=f=3200:t=q:w=1.2:g=1.5,
acompressor=threshold=-26dB:ratio=4:attack=8:release=160:makeup=3,
aecho=0.8:0.35:22|41:0.07|0.04,loudnorm=I=-19:TP=-2:LRA=6
```
- **Descrição para outra IA de voz:** voz masculina adulta brasileira, grave e fria, ritmo calmo e firme de relatório policial, frases curtas com pausas secas, quase sem emoção, sem dramatizar nem sussurrar; números e horários ditos devagar.
- **Pronúncia:** horários aparecem como `02H47` na tela, mas são falados "duas e quarenta e sete".
- Trechos do código original em `limiar-pipeline/`.

---

## 3. O que já foi produzido para o LIMIAR

| Produção | Formato | Resumo |
|---|---|---|
| Arquivo 001: O Copo Não Parou | longo 16:9 | narrador no canto esquerdo, câmera corporal do agente, 9 cenas |
| Arquivo 002: As Regras | longo 16:9 | vídeo antigo de celular, regras ilustradas, fotos, anomalia |
| Reels dos Arquivos 001 e 002 | 9:16 curto | versões virais |
| Regras para trabalhar (funcionários) | reel 60 s | 6 inserções do narrador, 28 cortes |
| Reel 1 "O copo não parou", Reel 2 "As regras do copo", Reel 3 "Quem estava sentado" | 9:16 | música de terror baixa (faixas do TikTok em loop) |
| São Borja: O Sexto Nome, Parte 1 | 9:16, 88 s | 6 jovens, um sexto nome (Irma); Partes 2 e 3 escritas, não renderizadas |
| Teaser "The Glass Didn't Stop" (jogo de mesa, caso 4471) | 45 s, 16:9 e 9:16 | só páginas do kit em PDF sobre mesa à luz de velas |

**Motor dos reels (como era feito):** cenas renderizadas em 3413x1920 e cortadas na vertical; legenda palavra por palavra com palavras-chave em vermelho; sintaxe `*palavra*` = vermelha e `[EXIBE|fala]` = a legenda mostra EXIBE e a voz fala "fala"; gradações azul, vermelho, branco e neutro; datamosh na troca de cor; cada frase encaixada no tempo com `atempo` (no máximo 1,35x); gancho de 0 a 6 s com uma palavra gigante por corte; final com flash, susto de meio segundo e cartela.

**Roteiros completos de São Borja** (3 partes, com tempos, cenas, legendas, música e capas): `sao-borja/`.

---

## 4. Motion para a arte autoral

Documentos: `motion-arte/ESTUDO_MOTION.md` (estudo e regras) e `motion-arte/REFERENCIAS_ANIMACAO.md` (16 estilos pesquisados com fontes). Código em `motion-arte/codigo/`:

- `motor.py`: primitivas
  - `desenhar()` write-on: o traço se revela seguindo a linha (ordem geodésica);
  - `desenhar_com_caneta()`: idem, com ponta de caneta vermelha;
  - `ferver()` line boil: 3 deformações alternadas a 12 fps;
  - `pisar()` animação "on twos" (12 fps dentro de 30 fps);
  - `pop()`, `overshoot()`, `antecipa`/`assentar` (nos modelos);
  - `mascara_pincel()` cortina diagonal de borda áspera; `mancha_tinta()` tinta que se espalha;
  - `recorte()` adesivo de papel com sombra; `meio_tom()` retícula; `riso()` impressão em 2 tintas desalinhadas;
  - `branquear()` troca o creme por branco; `Textos` camada de texto que fica sempre por cima.
- `teste_motion.py`: primeiro teste (20 s).
- `modelo_a_v2.py`: versão com line art no branco e textos por cima (20 s).
- `modelo_b.py`: "pôster riso", mais estilizado (15 s).

**Arquivos de arte necessários** (não estão no repositório, ficavam em `artes_ref/Artes/`): `Ilustração_Sem_Título 6.png` (logo ARYIT), `35.png` (AIT), `34.png` (busto), `36.png`, `37.png`, `ChatGPT Image 5 de fev. de 2026, 13_59_05.png` (mascote), `Ilustração_Sem_Título 2/3/4.png` (colunas), `Fundo 2/4/5/6.png`, `Portal orgânico...`, `Colagem diagonal...`, `Onda vermelha...`, `Grafismos geométricos...`, `Ruptura diagonal...`, `Vermelho vibrante...` e os dois losangos `Imagem_do_WhatsApp...removebg-preview.png`. As folhas de contato em `motion-arte/previews/sua_arte_folha_*.jpg` mostram todas as 34 peças.

**Próximos testes sugeridos:** quadros de impacto invertidos (estilo anime), linhas de velocidade e smear, página de quadrinho estilo Spider-Verse, morph espiral → losango → mascote → logo, vinheta da logo de 2 s, rabisco sobre vídeo real, grade brutalista, cortes na batida de música real.

---

## 5. Outros trabalhos desta conversa

- **Reel de games "O jogo te perdoa em segredo"** (44,8 s): gancho e chamada na câmera, explicação do pulo duplo e do tempo de coiote em pixel art (sprites 16x16, Press Start 2P, caminhos pontilhados vermelho/verde, relógio "0.1s"), SFX 8-bit 14 dB abaixo da voz, chiptune com ducking, transição glitch de pixels, cortes por detecção de fala e legendas sincronizadas por Whisper. Capa em `reel-games/previews/`.
- **Teste do p5.brush** ("A Casa da Frente", 27 s): história em 6 cenas pintadas em aquarela. Lições: a mistura de pigmentos do p5.brush deixa amarelo sobre azul verde (usar luz em p5 normal); preenchimentos do pincel são desenhados por último, chamar `brush.reBlend(); brush.reDraw();` antes de desenhar formas por cima. Código em `p5brush-historinha/`.
- **Teaser do jogo "The Glass Didn't Stop"**: briefing pedia tom lento, documentos fotocopiados, sem gore, paleta quase preto / osso / vermelho seco `#9A2B1F` / verde sensor `#2F5D57`. Código em `trailer-o-copo-nao-parou/codigo/` (`trailer.py` cenas, `audio.py` som com vozes Kokoro em inglês). As 3 imagens com sangue foram deixadas de fora.

---

## 6. Ferramentas e ambiente que funcionaram

- Python com numpy, OpenCV, Pillow, scipy, FFmpeg; Playwright/Chromium para renderizar p5.js.
- Kokoro offline (`kokoro-v1.0.int8.onnx` + `voices-v1.0.bin`) para vozes quando a internet bloqueia o Edge TTS.
- Whisper small (faster-whisper, int8) para transcrever e sincronizar legendas; passar o áudio como array numpy.
- Fontes: Anton, Bebas Neue, Cinzel, Oswald, Meddon, Press Start 2P, Montserrat, EB Garamond, Courier Prime (todas do Google Fonts).

---

## 7. O que se perdeu

O computador desta sessão foi reiniciado antes de o projeto ser enviado ao GitHub. Este repositório foi reconstruído a partir do histórico da conversa. **Não foi possível recuperar:**
- os vídeos e capas renderizados (MP4/JPG finais);
- o código mais antigo do pipeline LIMIAR (`episodio.py`, `avatar.py`, `reel_copo.py`, `capas.py`, `legendas_posts.md`, cenas dos Arquivos 001 e 002, `editar_reel.py` do reel de games) — só sobraram os trechos em `limiar-pipeline/` e a descrição acima;
- os arquivos enviados pelo usuário: as 34 artes (`Artes.rar`), os PDFs do jogo, as músicas do TikTok, os vídeos e áudios do reel de games, as logos do LIMIAR e os fundos das capas.

Para continuar, reenvie esses arquivos ao novo chat junto com este repositório.
