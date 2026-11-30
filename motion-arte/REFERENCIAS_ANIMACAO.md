# Referências de animação: base de estudo

Pesquisa de estilos e técnicas para animar a sua arte (vermelho, preto e branco, line art com grafismos tribais) em vídeos verticais.

**Legenda do status no motor:**
- ✅ já temos
- 🟡 temos em parte
- ⬜ ainda não temos

**Regras que valem para tudo:**
- Line art só em fundo branco.
- Textos sempre na camada de cima.

---

## 1. Os 12 princípios da animação (a base de tudo)

Foram criados pelos animadores da Disney Ollie Johnston e Frank Thomas no livro *The Illusion of Life* (1981) e hoje são adaptados para motion graphics.

| Princípio | O que é | Na sua arte | Status |
|---|---|---|---|
| Comprimir e esticar (squash and stretch) | A forma estica e encolhe, mantendo o volume | O mascote quicando e os stickers caindo | 🟡 (escala simples, sem preservar o volume) |
| Antecipação | Um pequeno movimento contrário antes da ação | A logo encolhe antes do impacto | ✅ `antecipa()` |
| Continuidade e sobreposição (follow-through) | Partes continuam se mexendo depois que o corpo para | Os grafismos balançam e amortecem depois de assentar | ✅ `assentar()` |
| Aceleração e desaceleração (slow in, slow out) | Nada começa nem para de repente | Todos os movimentos | ✅ `suave`, `sai_rapido`, `overshoot` |
| Arcos | Movimentos naturais seguem curvas | O rastro do grafismo 37 | 🟡 |
| Ação secundária | Um detalhe que se mexe junto com a ação principal | O olho do mascote piscando enquanto ele quica | ⬜ |
| Exagero | Ampliar a ação para ela ficar clara | Pop dos stickers e impactos | ✅ |

Para motion graphics, o guia da Morningstar recomenda um "esticar e comprimir" mais discreto, mantendo o volume.

## 2. Catálogo de estilos

### 2.1 Tipografia cinética
- **O que é:** palavras que entram no ritmo da voz ou da batida, uma por vez ou em pequenos grupos.
- **Por que funciona:** a maioria das pessoas rola o feed sem som, então o texto vira o "personagem principal".
- **Regras de quem faz:** frases curtas (de 5 a 20 palavras por bloco), hierarquia clara e não exagerar no efeito.
- **Na sua arte:** letras recortadas com leve inclinação, etiquetas vermelhas e pretas, e texto vazado com os seus grafismos dentro.
- **Status:** ✅ `Textos`, `texto_kin`, `palavra_gigante`, `cena_vazado`.

### 2.2 Animação limitada e "on twos"
- **O que é:** menos desenhos por segundo (12 em vez de 24), poses seguradas e ciclos repetidos.
- **Referência:** *Into the Spider-Verse* foi animado quase todo em twos, com trechos em ones e threes.
- **Na sua arte:** dá a cara artesanal que combina com o pincel.
- **Status:** ✅ `pisar()`.

### 2.3 Linha fervendo (line boil)
- **O que é:** o mesmo traço redesenhado algumas vezes e alternado, então a borda "treme" mesmo com a figura parada.
- **Ponto de atenção:** quanto mais preciso o redesenho, menor o tremor.
- **Status:** ✅ `ferver()`, com 3 deformações a 12 fps.

### 2.4 Escrita na tela e revelação do traço (write-on)
- **O que é:** o traço se desenha sozinho. No After Effects isso se faz com "Trim Paths" ou com "Stroke" usado como máscara.
- **Ponto na ponta da linha:** um truque comum é colocar um ponto na frente da linha.
- **Na sua arte:** é o efeito que mais combina com o seu estilo.
- **Status:** ✅ `desenhar()` com ordem geodésica, e ✅ ponta de caneta vermelha em `desenhar_com_caneta()`.

### 2.5 Quadros de borrão (smear frames)
- **O que é:** um ou dois quadros com a figura esticada, borrada ou multiplicada, ligando uma pose à outra.
- **Referência histórica:** citado no curta *The Dover Boys* (1942).
- **Regra do Spider-Verse:** o smear funciona por 1 ou 2 quadros; mais do que isso, distrai.
- **Status:** 🟡 só nas letras (`palavra_gigante`). Falta o smear nas peças e no mascote.

### 2.6 Quadros de impacto (impact frames, linguagem de anime)
- **O que é:** de 1 a 3 quadros de alto contraste, geralmente monocromáticos ou com cores invertidas, no instante do golpe. Às vezes viram um desenho rústico, como carvão.
- **Referência:** a Ufotable em *Demon Slayer*.
- **Na sua arte:** combina perfeitamente, já que a paleta é vermelho, preto e branco. A cena pode inverter para preto com traço branco, ou para vermelho chapado com silhueta preta, por 2 quadros.
- **Status:** ⬜ (hoje só temos flash branco e tremida).

### 2.7 Linhas de velocidade (speed lines)
- **O que é:** linhas que mostram direção e velocidade. Quanto mais densas, mais rápido.
- **Regras:** devem seguir o caminho do objeto e ficar pouco tempo na tela, senão perdem força.
- **Na sua arte:** linhas de pincel preto, ou as suas faixas de grafismo esticadas.
- **Status:** ⬜.

### 2.8 Estética de quadrinho impresso (a linha do Spider-Verse)
- **O que é:** retícula de pontos e hachura como sombra, cores fora de registro (como impressão offset), linhas de tinta de acento e cortes em painéis de HQ com bordas pretas.
- **Referência:** a continuação, *Across the Spider-Verse*, mistura vários estilos no mesmo filme (aquarela, respingos, nanquim).
- **Na sua arte:** os painéis podem ser as suas molduras fragmentadas, e a hachura pode ser o seu próprio traço.
- **Status:**
  - retícula: ✅ `meio_tom()`
  - desalinho de cor: ✅ `riso()`
  - painéis de HQ: ⬜
  - hachura como sombra: ⬜

### 2.9 Risografia, granulação e textura analógica
- **O que é:** o visual de impressão em poucas tintas, com registro que escorrega, grão e imperfeição. Aparece em trabalhos de estúdios como o dTAN e de artistas como Hiromu Oka.
- **Tendência:** nas listas de 2026, a nostalgia analógica (grão, VHS, filme) aparece como recorrente.
- **Status:** ✅ `riso()` e `grao()`.

### 2.10 Recorte de papel, colagem e mídia mista
- **O que é:** papel recortado com sombra, colagem de foto, ilustração e tipo. Está entre as tendências "feitas à mão" mais citadas para 2026.
- **Status:** ✅ `recorte()` com stop-motion de poses. ⬜ colagem com foto ou vídeo real.

### 2.11 Rabisco por cima de vídeo (doodle overlay)
- **O que é:** desenhos animados à mão (contornos, setas, círculos, brilhos) sobre um vídeo real. É muito usado em Reels.
- **Na sua arte:** os seus grafismos contornando você ou um produto num vídeo filmado. Aqui o traço pode ser branco, porque fica sobre vídeo e não sobre cor chapada.
- **Status:** ⬜ (precisa de um vídeo seu para testar).

### 2.12 Transição líquida e morph
- **O que é:** uma forma vira outra (morph é diferente de só mover ou escalar), ou um líquido cobre a tela e abre na próxima cena.
- **Status:** 🟡 tinta que se espalha (`mancha_tinta()`). ⬜ espiral virando losango, ou a logo virando o mascote.

### 2.13 Tipografia brutalista e grade suíça
- **O que é:** tipo gigante, grade rígida, alto contraste e paleta limitada. Em trabalhos como os de Mat Voyce, a grade comanda cada deslocamento e cada giro das letras.
- **Na sua arte:** blocos pretos e vermelhos numa grade, com as palavras trocando de célula na batida.
- **Status:** ⬜.

### 2.14 Edição com velocidade (velocity edit) e sincronia com a batida
- **O que é:** acelera e desacelera no ritmo da música, com cortes nas batidas.
- **Status:** ✅ cortes na batida fixa (120 BPM). ⬜ detectar as batidas de uma música real e fazer rampas de velocidade.

### 2.15 Logo em movimento (sistema de marca)
- **O que é:** uma vinheta curta da logo com som, sempre igual, que vira assinatura dos vídeos.
- **Na sua arte:** ARYIT ou AIT se desenhando, com impacto e o @.
- **Status:** 🟡 (existe dentro dos testes, falta uma vinheta isolada de 2 s).

### 2.16 Híbrido 2D e 3D
- **O que é:** elementos chapados num espaço com profundidade.
- **Na sua arte:** as suas camadas (fundo, colunas, stickers, texto) com parallax de profundidade quando a câmera se move.
- **Status:** 🟡 (deriva de câmera; falta a profundidade por camada).

## 3. Próximos testes sugeridos (do maior para o menor impacto)

1. **Pacote de ação:**
   - quadros de impacto invertidos (preto com traço branco, por 2 quadros);
   - linhas de velocidade de pincel;
   - smear nas peças;
   - comprimir e esticar preservando o volume.
2. **Página de quadrinho:**
   - as suas molduras viram painéis que se abrem um a um;
   - hachura no seu traço como sombra;
   - retícula e desalinho de cor.
3. **Vinheta da logo:** 2 s, com som, para abrir ou fechar todos os vídeos.
4. **Morph:** espiral → losango → mascote → logo, numa transição contínua.
5. **Rabisco por cima de vídeo real:** precisa de um vídeo seu falando ou mostrando algo.
6. **Grade brutalista** com as palavras do roteiro.
7. **Batida real:** detectar o ritmo de uma música que você escolher.

---

## Fontes

- Tendências: [Graphic Design Junction](https://graphicdesignjunction.com/2026/01/video-and-motion-creative-trends-2026/), [Linearity](https://www.linearity.io/blog/motion-design-trends/), [AutoAE](https://autoae.online/blog/motion-graphics-trends-2026), [Videobolt](https://blog.videobolt.net/post/top-motion-graphics-trends-2026), [Renderforest](https://www.renderforest.com/blog/design-trends-in-2026), [Renderforest (logos)](https://www.renderforest.com/blog/logo-animation-trends), [GarageFarm](https://garagefarm.net/blog/animation-trends-to-watch), [Designity](https://designity.com/blog/2d-animation-trends-2026)
- Animação limitada, line boil e smear: [Wikipedia: Limited animation](https://Www.Wikipedia.org/wiki/Limited_animation), [PremiumBeat: line boil](https://www.premiumbeat.com/blog/how-to-create-line-boil-animations), [Bloop: smear frames](https://www.bloopanimation.com/the-art-of-smear-frames/), [GarageFarm: smear frames](https://garagefarm.net/blog/smear-frames-enhancing-motion-in-animation), [StudioBinder](https://www.studiobinder.com/blog/types-of-animation-styles/?hl=en-US)
- Tipografia cinética: [DesignRush](https://www.designrush.com/best-designs/video/trends/8-25-seconds-to-impress-typography-animation-examples-that-maximize-viewer-retention), [OpenClip](https://openclip.app/templates/kinetic-typography-template), [Hera](https://hera.video/blog/kinetic-typography-video-generator-guide), [Influencers Time](https://www.influencers-time.com/kinetic-typography-boost-video-retention-on-tiktok-and-reels/)
- Riso e retícula: [It's Nice That: Hiromu Oka](https://www.itsnicethat.com/articles/hiromu-oka-hodo-station-process-animation-051222), [It's Nice That: dTAN](https://www.itsnicethat.com/articles/dtan-studio-graphic-design-discover-230725), [Design Shack](https://designshack.net/articles/inspiration/risograph-style-backgrounds), [Jonathan Stephens](https://jonathanstephens.us/play/riso/)
- Princípios: [Morningstar Design](https://design.morningstar.com/foundations/motion), [Bloop](https://www.bloopanimation.com/the-12-principles-of-animation/), [Creative Bloq](https://www.creativebloq.com/advice/understand-the-12-principles-of-animation)
- Escrita na tela: [Noble Desktop](https://www.nobledesktop.com/learn/after-effects/stroke-animation), [ProVideo Coalition](https://www.provideocoalition.com/after-effects-hidden-gems-weekly-revealing-curved-shapes/), [Apple Motion](https://support.apple.com/guide/motion/motn173b4e98/mac)
- Spider-Verse: [Creative Bloq](https://creativebloq.com/features/how-into-the-spider-verse-got-its-mind-blowing-look), [AWN](https://www.awn.com/print/animationworld/rewriting-visual-rule-book-spider-man-spider-verse), [Foundry](https://www.foundry.com/insights/film-tv/graphic-look-in-comp-spiderman), [Foundry (Across)](https://foundry.com/insights/film-tv/across-the-spider-verse-nuke-mari-katana), [Cartoon Brew](https://www.cartoonbrew.com/?p=167321)
- Impacto e linhas de velocidade: [80.lv](https://80.lv/articles/learn-how-to-add-accents-to-your-animations-with-impact-frames), [Demon Slayer visual grammar](https://jbsiraudin.github.io/blog/demon-slayer-visual-grammar), [Wikipedia: Motion lines](https://en.wikipedia.org/wiki/Motion_lines), [PremiumBeat: speed lines](https://www.premiumbeat.com/blog/create-anime-speed-lines-after-effects/)
- Morph: [SVGator](https://www.svgator.com/blog/morphing-animation/), [Motion Design School](https://motiondesign.school/blog/morphing-study-how-to-create-animated-transition/), [Adobe](https://www.adobe.com/uk/creativecloud/animation/discover/morphing-in-animation)
- Rabisco: [Picsart](https://picsart.com/blog/ai-doodle-trend/)
- Velocity: [CapCut](https://www.capcut.com/resource/how-to-do-velocity-on-capcut), [VideoProc](https://www.videoproc.com/video-editor/how-to-make-a-velocity-edit.htm)
- Brutalismo e grade: [Inspiration Grid: Xtian Miller](https://theinspirationgrid.com/typographic-tension-the-experimental-kinetic-posters-of-xtian-miller), [Foro3D: Mat Voyce](https://foro3d.com/en/2026/agosto/tipografia-suiza-en-movimiento-el-orden-visual-de-mat-voyce.html), [Kittl](https://www.kittl.com/blogs/brutalist-art-style-guide-adv/), [Tuts+](https://design.tutsplus.com/articles/rebellious-design-brutalism-meets-90s-graphic-design--cms-42086)
