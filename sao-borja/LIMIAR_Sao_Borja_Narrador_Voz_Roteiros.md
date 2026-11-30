# LIMIAR | São Borja: O Sexto Nome (Partes 1, 2 e 3)

Pacote para recriar a série em outra IA: o narrador, a voz e os três roteiros com tempos, cenas, legendas, música e capa.

**Arquivos deste pacote**
- `narrador/folha_expressoes.webp`: as 12 expressões do narrador (a referência oficial).
- `narrador/logo_limiar.webp` e `narrador/emblema_limiar.webp`: as logos do canal.
- `voz/amostra_voz_parte1.wav`: a narração da Parte 1 sem música (88 s), para clonar ou comparar a voz.
- `capas/`: as capas das três partes.

---

## 1. O NARRADOR (personagem)

**Quem é:** o narrador do LIMIAR, uma organização que investiga casos que a polícia arquivou. Ele se apresenta sempre com "Eu sou do LIMIAR." Nunca diz o próprio nome. Fala como quem lê um relatório: frio, calmo, sem pressa, com uma ironia muito discreta.

**Aparência (siga a folha de expressões):**
- Silhueta totalmente preta, sem nenhum traço de pele. Busto, enquadrado do peito para cima.
- Chapéu preto de aba muito larga e reta, copa baixa e achatada (estilo chapéu de fazendeiro ou de pastor antigo).
- Pescoço longo e fino, que se abre em ombros largos e pontudos, como uma capa ou um sobretudo de gola alta.
- Olhos: dois pontos vermelhos pequenos e brilhantes. Não tem nariz nem orelhas visíveis.
- Boca: quando sorri, aparecem dentes brancos, finos e pontudos, como de serra. Em repouso, a boca é só uma linha branca fina.
- Contorno vermelho fino em volta de toda a silhueta. Textura de lápis preto ou carvão, com hachuras leves no corpo.

**Prompt de imagem (em inglês, que funciona melhor na maioria das IAs):**
```
A faceless shadow figure, bust portrait, completely black silhouette with charcoal pencil texture,
wide flat-brimmed black hat with a low flat crown, long thin neck widening into broad sharp pointed
shoulders like a high-collared black coat, two small glowing red dot eyes, a thin white line mouth,
thin red rim outline around the whole silhouette, no skin, no nose, no ears, eerie, minimalist horror
illustration, dark cinematic lighting, vertical 9:16
```
Para cada expressão, troque o trecho da boca:
- **neutro:** `a thin white line mouth`
- **sorriso_pequeno:** `a small grin with tiny sharp white teeth`
- **sorriso_largo:** `a huge wide grin full of sharp jagged white teeth`
- **malicia:** `a crooked sly side grin with sharp teeth`
- **surpreso:** `a small round open mouth ringed with sharp teeth`
- **raiva:** `angry slanted red eyes, clenched sharp teeth`
- **calmo:** `closed curved red eyes, a thin calm smile`

**Prompt negativo:** `face, skin, nose, realistic human, colorful, cartoon cute, text, watermark`

**Como ele aparece nos vídeos:**
- Centralizado, ocupando a parte de baixo do quadro vertical, com a boca mexendo junto com a voz.
- Tem um leve balanço de respiração e pisca os olhos de vez em quando.
- Cada aparição usa uma luz de fundo diferente (descrita no mapa de cenas):
  - corredor azul;
  - corredor vermelho;
  - porta com luz vermelha;
  - fundo branco com só a silhueta e os olhos acesos;
  - fundo preto de gravação (REC).

---

## 2. A VOZ

**Voz principal:** Microsoft Edge TTS, `pt-BR-AntonioNeural`, velocidade +0%, tom -10Hz.
**Voz reserva** (usada na amostra deste pacote, porque o Edge estava bloqueado aqui): Kokoro, voz `pm_santa`, velocidade 1,08.

**Como descrever a voz em outra IA** (ElevenLabs, CapCut ou outro gerador):
> Voz masculina adulta, brasileira, grave e fria. Ritmo calmo e firme, de quem lê um relatório policial. Frases curtas e pausas secas entre elas. Quase sem emoção, só uma tensão contida. Sotaque neutro. Sem dramatizar nem sussurrar. Os números e horários são ditos devagar e com clareza.

Se a IA pedir ajustes:
- estabilidade alta (cerca de 70%);
- estilo baixo;
- velocidade normal ou 5% mais rápida.

**Tratamento de áudio "arquivista"** (aplicado depois da voz, em FFmpeg):
```
aresample=44100,asetrate=44100*0.95,aresample=44100,atempo=1/0.95,highpass=f=95,lowpass=f=9500,
equalizer=f=150:t=q:w=1:g=2.5,equalizer=f=3200:t=q:w=1.2:g=1.5,
acompressor=threshold=-26dB:ratio=4:attack=8:release=160:makeup=3,
aecho=0.8:0.35:22|41:0.07|0.04,loudnorm=I=-19:TP=-2:LRA=6
```
Em palavras: deixa a voz 5% mais grave sem mudar a velocidade, reforça o grave e a presença, aplica uma compressão pesada e uma sala seca e curta.

**Regras de pronúncia:**
- Os horários na tela aparecem como `02H47`, mas a voz fala "duas e quarenta e sete".
- "I. S." é dito "i, ésse".

---

## 3. REGRAS DA SÉRIE

- **Formato:** vertical 1080x1920, 24 fps, de 88 a 90 s por parte.
- **Gancho (0 a 6 s):** um corte por segundo, cada corte com uma palavra gigante no centro.
- **Legendas:** palavra por palavra, em maiúsculas brancas com contorno, e as palavras-chave em vermelho (as que estão em negrito nas tabelas).
- **Cor:** a imagem é quase toda monocromática (azul, vermelho ou branco). A única cor viva é o amarelo da meia de bebê.
- **Final:** flash branco, um susto de meio segundo e a cartela preta "Obra de ficção. Nomes e fatos inventados. Não reproduza o jogo."
- **O que nunca entra:**
  - sangue ou violência gráfica;
  - instruções de como jogar o jogo do copo;
  - rostos de pessoas reais.
- Os jovens aparecem só como silhuetas, mãos ou objetos.
- Nos roteiros não se usam travessões.

**Personagens (todos fictícios):**

| Nome | Idade | Detalhe | Pista ligada a Irma |
|---|---|---|---|
| Bianca | 18 | Dona da casa (é do avô dela). Chamou todos. | O chaveiro "I. S." |
| Rafael | 19 | O cético, camisa 47. | Nasceu às 02h47, nas mãos de Irma. |
| Júlia | 16 | A mais nova, prima da Bianca. | A meia amarela; foi a última que Irma pegou no colo. |
| Matheus | 18 | Fazia as perguntas, linha vermelha no pulso. | A linha vermelha que Irma amarrava. |
| Camila | 17 | Fez o papel do jogo. | O nome dela foi escolhido por uma enfermeira. |
| Lucas | 17 | Não jogou, só filmou. | A canção de ninar do berçário. |
| Irma Seibel | n/a | Enfermeira do turno da noite da maternidade. | Morreu na casa às 02h47. |

---

## PARTE 1: A Noite

**Título:** São Borja | O Sexto Nome, Parte 1: A Noite  
**Duração:** 88 s, vertical 1080x1920.

### Roteiro só da narração (texto para colar no gerador de voz)

```
Seis jovens. Uma noite sem luz.
E um nome que nenhum deles escreveu.
Eu sou do LIMIAR.
Este caso é de São Borja, interior do Rio Grande do Sul.
Junho. A noite mais fria do ano.
Uma casa de campo do avô da Bianca.
Bianca, dezoito. Chamou todo mundo.
Rafael, dezenove. O cético. Camisa de futebol número quarenta e sete.
Júlia, dezesseis. A mais nova. Prima da Bianca.
Matheus, dezoito. Fazia as perguntas. Linha vermelha no pulso desde criança.
Camila, dezessete. Fez o papel numa folha que achou na gaveta da cozinha.
E o Lucas, dezessete. Não jogou. Filmou tudo.
Às onze, o temporal derrubou a luz. Seis cadeiras. Cinco ocupadas.
Às uma e cinquenta e oito, o Lucas tirou uma foto com flash.
Atrás deles, uma parede cheia de fotos pequenas.
A Júlia achou uma meia de bebê amarela na janela. Deixou lá.
Camila escreveu na margem os cinco nomes de quem jogava.
Ela jura: o papel estava em branco.
Às duas e quarenta e sete, o copo se mexeu pela primeira vez.
Na cozinha, um relógio parado há anos. Marcando duas e quarenta e sete.
Júlia e Rafael falaram juntos. A mesma frase.
Ela tá com frio.
O copo correu. A vela apagou.
Na luz da lanterna, a meia amarela estava no centro do papel.
E na margem não havia cinco nomes. Havia seis.
O sexto, à mão, em letra antiga. Irma.
Ninguém ali conhece uma Irma.
```

### Roteiro completo com tempos

| Tempo | Fala (como é dita) | Legenda na tela (negrito = palavra vermelha) |
|---|---|---|
| 0:00.1 | Seis jovens. Uma noite sem luz. | SEIS JOVENS. UMA NOITE SEM LUZ. |
| 0:02.6 | E um nome que nenhum deles escreveu. | E UM NOME QUE NENHUM DELES **ESCREVEU**. |
| 0:06.0 | Eu sou do LIMIAR. | EU SOU DO **LIMIAR**. |
| 0:07.6 | Este caso é de São Borja, interior do Rio Grande do Sul. | ESTE CASO É DE SÃO BORJA, INTERIOR DO RIO GRANDE DO SUL. |
| 0:11.0 | Junho. A noite mais fria do ano. | JUNHO. A NOITE MAIS **FRIA** DO ANO. |
| 0:13.4 | Uma casa de campo do avô da Bianca. | UMA CASA DE CAMPO DO AVÔ DA BIANCA. |
| 0:16.0 | Bianca, dezoito. Chamou todo mundo. | BIANCA, DEZOITO. CHAMOU TODO MUNDO. |
| 0:18.0 | Rafael, dezenove. O cético. Camisa de futebol número quarenta e sete. | RAFAEL, DEZENOVE. O CÉTICO. CAMISA DE FUTEBOL NÚMERO **47**. |
| 0:22.0 | Júlia, dezesseis. A mais nova. Prima da Bianca. | JÚLIA, DEZESSEIS. A MAIS NOVA. PRIMA DA BIANCA. |
| 0:25.0 | Matheus, dezoito. Fazia as perguntas. Linha vermelha no pulso desde criança. | MATHEUS, DEZOITO. FAZIA AS PERGUNTAS. LINHA **VERMELHA** NO PULSO DESDE CRIANÇA. |
| 0:29.0 | Camila, dezessete. Fez o papel numa folha que achou na gaveta da cozinha. | CAMILA, DEZESSETE. FEZ O PAPEL NUMA FOLHA QUE ACHOU NA **GAVETA** DA COZINHA. |
| 0:34.0 | E o Lucas, dezessete. Não jogou. Filmou tudo. | E O LUCAS, DEZESSETE. NÃO JOGOU. **FILMOU** TUDO. |
| 0:37.0 | Às onze, o temporal derrubou a luz. Seis cadeiras. Cinco ocupadas. | ÀS ONZE, O TEMPORAL DERRUBOU A LUZ. SEIS CADEIRAS. CINCO **OCUPADAS**. |
| 0:41.0 | Às uma e cinquenta e oito, o Lucas tirou uma foto com flash. | ÀS 01H58, O LUCAS TIROU UMA FOTO COM FLASH. |
| 0:44.2 | Atrás deles, uma parede cheia de fotos pequenas. | ATRÁS DELES, UMA PAREDE CHEIA DE FOTOS **PEQUENAS**. |
| 0:47.0 | A Júlia achou uma meia de bebê amarela na janela. Deixou lá. | A JÚLIA ACHOU UMA **MEIA** DE BEBÊ AMARELA NA JANELA. DEIXOU LÁ. |
| 0:52.0 | Camila escreveu na margem os cinco nomes de quem jogava. | CAMILA ESCREVEU NA MARGEM OS CINCO NOMES DE QUEM JOGAVA. |
| 0:55.4 | Ela jura: o papel estava em branco. | ELA JURA: O PAPEL ESTAVA EM **BRANCO**. |
| 0:58.0 | Às duas e quarenta e sete, o copo se mexeu pela primeira vez. | ÀS **02H47**, O COPO SE MEXEU PELA PRIMEIRA VEZ. |
| 1:02.0 | Na cozinha, um relógio parado há anos. Marcando duas e quarenta e sete. | NA COZINHA, UM RELÓGIO **PARADO** HÁ ANOS. MARCANDO 02H47. |
| 1:05.0 | Júlia e Rafael falaram juntos. A mesma frase. | JÚLIA E RAFAEL FALARAM JUNTOS. A MESMA FRASE. |
| 1:07.4 | Ela tá com frio. | ELA TÁ COM **FRIO**. |
| 1:09.0 | O copo correu. A vela apagou. | O COPO CORREU. A VELA **APAGOU**. |
| 1:11.0 | Na luz da lanterna, a meia amarela estava no centro do papel. | NA LUZ DA LANTERNA, A MEIA AMARELA ESTAVA NO **CENTRO** DO PAPEL. |
| 1:15.0 | E na margem não havia cinco nomes. Havia seis. | E NA MARGEM NÃO HAVIA CINCO NOMES. HAVIA **SEIS**. |
| 1:18.0 | O sexto, à mão, em letra antiga. Irma. | O SEXTO, À MÃO, EM LETRA ANTIGA. **IRMA**. |
| 1:21.0 | Ninguém ali conhece uma Irma. | NINGUÉM ALI CONHECE UMA IRMA. |

### Mapa de cenas (o que aparece na tela)

| Início | Cena | Cor | O que mostrar |
|---|---|---|---|
| 0:00.0 | mesa_velas | azul frio | Mesa redonda vista de cima, velas acesas, papel do jogo no centro, mãos em volta. Palavra gigante na tela: **SEIS**. |
| 0:01.0 | temporal | azul frio | Janela da casa de campo, chuva forte, relâmpago, a luz da casa se apaga. Palavra gigante na tela: **SEM LUZ**. |
| 0:02.0 | margem_borrada | azul frio | Margem do papel com nomes a lápis, borrados, ilegíveis. Palavra gigante na tela: **UM NOME**. |
| 0:03.0 | copo_vela | vermelho | Copo de vidro virado no papel, iluminado por uma vela. Palavra gigante na tela: **NINGUÉM**. |
| 0:04.0 | lapis | vermelho | Close de um lápis sobre o papel, sem ninguém segurando. Palavra gigante na tela: **ESCREVEU**. |
| 0:05.0 | relogio | vermelho | Relógio de parede antigo da cozinha, parado em 02h47. Palavra gigante na tela: **02H47**. |
| 0:06.0 | narrador:1 | azul frio | **NARRADOR na tela**, centralizado. Luz: fundo de corredor escuro com luz azulada. Expressões: neutro. |
| 0:11.0 | estrada_casa | azul frio | Estrada de terra à noite, casa de campo isolada ao fundo, frio e neblina. |
| 0:16.0 | velas_acende | azul frio | Mão acendendo velas uma a uma sobre a mesa. |
| 0:18.0 | camisa47 | azul frio | Camisa de futebol número 47 pendurada numa cadeira. |
| 0:22.0 | mochila | azul frio | Mochila de adolescente apoiada no chão, perto da porta. |
| 0:25.0 | pulso_linha | vermelho | Close de um pulso com uma linha vermelha amarrada. |
| 0:29.0 | gaveta | azul frio | Gaveta de cozinha aberta com uma folha de papel antiga dentro. |
| 0:34.0 | narrador:2 | azul frio | **NARRADOR na tela**, centralizado. Luz: fundo de corredor escuro com luz azulada. Expressões: neutro, depois malicia (+1.6s). |
| 0:37.0 | cadeiras_seis | azul frio | Mesa vista de cima com seis cadeiras, cinco ocupadas por silhuetas, uma vazia. |
| 0:41.0 | flash_parede | branco estourado / dessaturado | Foto com flash estourado: os jovens na mesa e, atrás, uma parede coberta de fotos pequenas. |
| 0:47.0 | meia_janela | neutro (só a meia amarela tem cor) | Meia de bebê amarela de lã no parapeito da janela. |
| 0:52.0 | narrador:3 | vermelho | **NARRADOR na tela**, centralizado. Luz: corredor tingido de vermelho, rosto na sombra. Expressões: neutro, depois sorriso_pequeno (+3.2s). |
| 0:58.0 | copo_desliza | vermelho | O copo deslizando sozinho sobre o papel, rastro de movimento. |
| 1:02.0 | relogio | vermelho | Relógio de parede antigo da cozinha, parado em 02h47. |
| 1:05.0 | narrador:4 | vermelho | **NARRADOR na tela**, centralizado. Luz: luz vermelha vindo de uma porta à direita. Expressões: surpreso, depois neutro (+2.2s). |
| 1:09.0 | vela_apaga | branco estourado / dessaturado | Vela se apagando, fumaça subindo, tudo escurece. |
| 1:11.0 | meia_centro | neutro (só a meia amarela tem cor) | Na luz de uma lanterna, a meia amarela no centro do papel do jogo. |
| 1:15.0 | margem_seis | branco estourado / dessaturado | Margem do papel com seis nomes. O sexto, Irma, em letra cursiva antiga. |
| 1:18.0 | narrador:5 | branco estourado / dessaturado | **NARRADOR na tela**, centralizado. Luz: fundo branco, só a silhueta preta e os olhos vermelhos acesos. Expressões: neutro. |
| 1:21.0 | narrador:6 | preto | **NARRADOR na tela**, centralizado. Luz: fundo preto total, estilo gravação REC. Expressões: neutro, depois sorriso_largo (+1.0s). |
| 1:23.0 | flash | preto | Flash branco de 3 quadros (susto). |
| 1:23.1 | susto_poltrona | neutro (só a meia amarela tem cor) | Susto final: uma poltrona antiga no escuro, com uma silhueta sentada. |
| 1:23.9 | cartela | preto | Cartela preta com texto branco: 'Obra de ficção. Nomes e fatos inventados. Não reproduza o jogo.' |

**Música:** tiktok_30s.mp3 de 0:00.0 a 0:58.0 (trecho da faixa a partir de 0s); tiktok_106s.mp3 de 0:58.0 a 1:23.0 (trecho da faixa a partir de 0s). Volume médio baixo (cerca de -31 dBFS), abaixando quando a voz fala.  
**Efeitos:** raspar em 0:58.2, vela em 1:09.0; flash + estalo no susto final.  
**Capa:** fundo 'porta', faixa 'SÃO BORJA | PARTE 1', título UM NOME / QUE NINGUÉM / **ESCREVEU**, rodapé 'QUEM É IRMA?'.


---

## PARTE 2: Os Dias Depois

**Título:** São Borja | O Sexto Nome, Parte 2: Os Dias Depois  
**Duração:** 89 s, vertical 1080x1920.

### Roteiro só da narração (texto para colar no gerador de voz)

```
Ninguém conhecia a Irma.
Então como a Irma conhecia os seis?
Eu sou do LIMIAR.
São Borja, os três dias depois do jogo.
Dia um. Bianca devolveu a chave da casa ao avô.
No chaveiro, uma plaquinha gasta. i, ésse.
Lucas acordou com o celular tocando uma canção de ninar.
Às duas e quarenta e sete. Ele nunca baixou essa música.
A mãe dele reconheceu. Uma enfermeira cantava isso no berçário, na noite em que ele nasceu.
Dia dois. A meia amarela apareceu na mochila da Júlia.
A mesma lã do cobertor que ela tem desde bebê.
A linha vermelha do Matheus sumiu do pulso.
Apareceu amarrada no copo do jogo. O copo tinha ficado na casa.
Camila perguntou à mãe quem escolheu o nome dela. Uma enfermeira.
Dia três. O grupo rachou.
Bianca e Camila querem esquecer. Lucas e Júlia querem saber. Matheus quer jogar de novo.
E o Rafael parou de responder.
A última mensagem chegou às duas e quarenta e sete.
A certidão de nascimento dele. Hora do parto: duas e quarenta e sete.
Agora a prova.
A foto do flash, uma e cinquenta e oito. Antes de alguém tocar no copo.
Camila jura que o papel estava em branco. Na foto, a margem já tem seis nomes.
E a parede atrás deles? São fotos de bebês. Centenas.
Quem guarda bebê dos outros na parede?
Na terceira noite, Matheus voltou sozinho à casa. Deixou uma câmera ligada.
Duas e quarenta e sete. A porta abre. É o Rafael. Descalço. Senta na cadeira vazia.
No dia seguinte, ele jura que dormiu em casa.
```

### Roteiro completo com tempos

| Tempo | Fala (como é dita) | Legenda na tela (negrito = palavra vermelha) |
|---|---|---|
| 0:00.1 | Ninguém conhecia a Irma. | NINGUÉM CONHECIA A IRMA. |
| 0:01.9 | Então como a Irma conhecia os seis? | ENTÃO COMO A IRMA CONHECIA OS **SEIS**? |
| 0:06.0 | Eu sou do LIMIAR. | EU SOU DO **LIMIAR**. |
| 0:07.4 | São Borja, os três dias depois do jogo. | SÃO BORJA, OS TRÊS DIAS DEPOIS DO JOGO. |
| 0:10.0 | Dia um. Bianca devolveu a chave da casa ao avô. | DIA UM. BIANCA DEVOLVEU A CHAVE DA CASA AO AVÔ. |
| 0:13.2 | No chaveiro, uma plaquinha gasta. i, ésse. | NO CHAVEIRO, UMA PLAQUINHA GASTA. **I. S.**. |
| 0:16.0 | Lucas acordou com o celular tocando uma canção de ninar. | LUCAS ACORDOU COM O CELULAR TOCANDO UMA CANÇÃO DE **NINAR**. |
| 0:19.4 | Às duas e quarenta e sete. Ele nunca baixou essa música. | ÀS 02H47. ELE NUNCA BAIXOU ESSA MÚSICA. |
| 0:22.0 | A mãe dele reconheceu. Uma enfermeira cantava isso no berçário, na noite em que ele nasceu. | A MÃE DELE RECONHECEU. UMA ENFERMEIRA CANTAVA ISSO NO **BERÇÁRIO**, NA NOITE EM QUE ELE NASCEU. |
| 0:28.0 | Dia dois. A meia amarela apareceu na mochila da Júlia. | DIA DOIS. A MEIA AMARELA APARECEU NA MOCHILA DA JÚLIA. |
| 0:31.2 | A mesma lã do cobertor que ela tem desde bebê. | A MESMA **LÃ** DO COBERTOR QUE ELA TEM DESDE BEBÊ. |
| 0:34.0 | A linha vermelha do Matheus sumiu do pulso. | A LINHA VERMELHA DO MATHEUS SUMIU DO PULSO. |
| 0:36.4 | Apareceu amarrada no copo do jogo. O copo tinha ficado na casa. | APARECEU AMARRADA NO **COPO** DO JOGO. O COPO TINHA FICADO NA CASA. |
| 0:40.0 | Camila perguntou à mãe quem escolheu o nome dela. Uma enfermeira. | CAMILA PERGUNTOU À MÃE QUEM ESCOLHEU O NOME DELA. UMA **ENFERMEIRA**. |
| 0:44.0 | Dia três. O grupo rachou. | DIA TRÊS. O GRUPO **RACHOU**. |
| 0:46.0 | Bianca e Camila querem esquecer. Lucas e Júlia querem saber. Matheus quer jogar de novo. | BIANCA E CAMILA QUEREM ESQUECER. LUCAS E JÚLIA QUEREM SABER. MATHEUS QUER JOGAR DE NOVO. |
| 0:51.0 | E o Rafael parou de responder. | E O RAFAEL PAROU DE **RESPONDER**. |
| 0:53.0 | A última mensagem chegou às duas e quarenta e sete. | A ÚLTIMA MENSAGEM CHEGOU ÀS 02H47. |
| 0:55.4 | A certidão de nascimento dele. Hora do parto: duas e quarenta e sete. | A CERTIDÃO DE NASCIMENTO DELE. HORA DO PARTO: **02H47**. |
| 0:58.0 | Agora a prova. | AGORA A **PROVA**. |
| 0:59.2 | A foto do flash, uma e cinquenta e oito. Antes de alguém tocar no copo. | A FOTO DO FLASH, 01H58. ANTES DE ALGUÉM TOCAR NO COPO. |
| 1:03.0 | Camila jura que o papel estava em branco. Na foto, a margem já tem seis nomes. | CAMILA JURA QUE O PAPEL ESTAVA EM BRANCO. NA FOTO, A MARGEM JÁ TEM **SEIS** NOMES. |
| 1:08.0 | E a parede atrás deles? São fotos de bebês. Centenas. | E A PAREDE ATRÁS DELES? SÃO FOTOS DE **BEBÊS**. CENTENAS. |
| 1:11.6 | Quem guarda bebê dos outros na parede? | QUEM GUARDA BEBÊ DOS OUTROS NA PAREDE? |
| 1:14.0 | Na terceira noite, Matheus voltou sozinho à casa. Deixou uma câmera ligada. | NA TERCEIRA NOITE, MATHEUS VOLTOU SOZINHO À CASA. DEIXOU UMA **CÂMERA** LIGADA. |
| 1:18.0 | Duas e quarenta e sete. A porta abre. É o Rafael. Descalço. Senta na cadeira vazia. | 02H47. A PORTA ABRE. É O RAFAEL. **DESCALÇO**. SENTA NA CADEIRA VAZIA. |
| 1:22.0 | No dia seguinte, ele jura que dormiu em casa. | NO DIA SEGUINTE, ELE JURA QUE DORMIU EM **CASA**. |

### Mapa de cenas (o que aparece na tela)

| Início | Cena | Cor | O que mostrar |
|---|---|---|---|
| 0:00.0 | margem_irma | branco estourado / dessaturado | Close do nome IRMA escrito à mão, letra cursiva antiga, na margem do papel. Palavra gigante na tela: **IRMA**. |
| 0:01.0 | celulares | azul frio | Seis celulares acendendo ao mesmo tempo sobre uma mesa escura. Palavra gigante na tela: **SEIS**. |
| 0:02.0 | meia_mochila | neutro (só a meia amarela tem cor) | Meia amarela de bebê saindo do zíper de uma mochila. Palavra gigante na tela: **CONHECIA**. |
| 0:03.0 | copo_linha | vermelho | O copo do jogo com uma linha vermelha amarrada em volta. Palavra gigante na tela: **VOCÊ**. |
| 0:04.0 | celular_0247 | vermelho | Tela de celular tocando, relógio marcando 02:47. Palavra gigante na tela: **02H47**. |
| 0:05.0 | cadeira_vazia_escura | vermelho | Uma cadeira vazia num cômodo escuro, luz fraca de cima. Palavra gigante na tela: **QUEM**. |
| 0:06.0 | narrador:1 | azul frio | **NARRADOR na tela**, centralizado. Luz: fundo de corredor escuro com luz azulada. Expressões: neutro, depois malicia (+1.2s). |
| 0:10.0 | chaveiro | azul frio | Chaveiro antigo com plaquinha de metal gasta gravada 'I. S.'. |
| 0:16.0 | celular_0247 | azul frio | Tela de celular tocando, relógio marcando 02:47. |
| 0:22.0 | bercario | azul frio | Berçário antigo de hospital, berços enfileirados, luz noturna amarelada. |
| 0:28.0 | meia_cobertor | neutro (só a meia amarela tem cor) | A meia amarela ao lado de um cobertor de bebê feito da mesma lã. |
| 0:34.0 | copo_linha | vermelho | O copo do jogo com uma linha vermelha amarrada em volta. |
| 0:40.0 | certidao_gaveta | azul frio | Gaveta com documentos de família e uma certidão de nascimento por cima. |
| 0:44.0 | narrador:2 | vermelho | **NARRADOR na tela**, centralizado. Luz: corredor tingido de vermelho, rosto na sombra. Expressões: neutro. |
| 0:46.0 | mensagens | azul frio | Tela de grupo de mensagens: conversas rachando, uma última mensagem às 02:47. |
| 0:51.0 | narrador:3 | vermelho | **NARRADOR na tela**, centralizado. Luz: luz vermelha vindo de uma porta à direita. Expressões: neutro, depois raiva (+1.6s). |
| 0:55.0 | certidao | vermelho | Close de uma certidão de nascimento: 'Hora do parto: 02h47'. |
| 0:58.0 | narrador:4 | azul frio | **NARRADOR na tela**, centralizado. Luz: fundo de corredor escuro com luz azulada. Expressões: sorriso_pequeno. |
| 1:01.0 | flash_parede | branco estourado / dessaturado | Foto com flash estourado: os jovens na mesa e, atrás, uma parede coberta de fotos pequenas. |
| 1:03.0 | margem_seis | branco estourado / dessaturado | Margem do papel com seis nomes. O sexto, Irma, em letra cursiva antiga. |
| 1:08.0 | parede_bebes | branco estourado / dessaturado | A parede da casa: centenas de fotos pequenas de bebês recém-nascidos. |
| 1:14.0 | camera_tripe | vermelho | Câmera num tripé, luz vermelha de gravação, apontada para a mesa. |
| 1:18.0 | noturna | neutro (só a meia amarela tem cor) | Imagem de câmera noturna (verde e granulada): a porta abre e um rapaz entra. |
| 1:20.4 | pes_noturna | neutro (só a meia amarela tem cor) | Câmera noturna: pés descalços andando até a cadeira vazia. |
| 1:22.0 | narrador:5 | preto | **NARRADOR na tela**, centralizado. Luz: fundo preto total, estilo gravação REC. Expressões: neutro, depois sorriso_largo (+1.8s). |
| 1:25.0 | flash | preto | Flash branco de 3 quadros (susto). |
| 1:25.1 | susto_sentado | neutro (só a meia amarela tem cor) | Susto final: silhueta de alguém sentado na cadeira vazia, olhando para a câmera. |
| 1:25.9 | cartela | preto | Cartela preta com texto branco: 'Obra de ficção. Nomes e fatos inventados. Não reproduza o jogo.' |

**Música:** tiktok_106s.mp3 de 0:00.0 a 1:00.0 (trecho da faixa a partir de 40s); tiktok_30s.mp3 de 1:00.0 a 1:25.0 (trecho da faixa a partir de 0s). Volume médio baixo (cerca de -31 dBFS), abaixando quando a voz fala.  
**Efeitos:** vibra em 0:16.2, vibra em 0:04.0, porta em 1:18.2; flash + estalo no susto final.  
**Capa:** fundo 'arquivo', faixa 'SÃO BORJA | PARTE 2', título ELA / CONHECIA / **OS SEIS**, rodapé 'ÀS 02H47 ELE VOLTOU'.


---

## PARTE 3: Irma

**Título:** São Borja | O Sexto Nome, Parte 3: Irma  
**Duração:** 90 s, vertical 1080x1920.

### Roteiro só da narração (texto para colar no gerador de voz)

```
Hoje você descobre quem é a Irma.
E por que ela estava nos seis.
Eu sou do LIMIAR.
Irma Seibel. Enfermeira do turno da noite na maternidade de São Borja.
Aposentada, morou naquela casa de campo. i, ésse no chaveiro.
O avô da Bianca comprou a casa de um sobrinho dela.
Ela morreu lá, num inverno sem luz. Às duas e quarenta e sete. O relógio parou junto.
A parede da foto: três mil bebês que ela fez nascer. Seis são eles.
Rafael nasceu às duas e quarenta e sete, nas mãos dela. Daí o quarenta e sete.
A meia amarela, ela tricotava para cada bebê. A linha vermelha, amarrava nas noites frias.
A canção do Lucas era a do berçário. Camila era o nome da filha que ela nunca teve.
Ela tá com frio. Rafael e Júlia. O primeiro e a última que ela pegou no colo, daquela mesa.
A cadeira vazia ficava onde era a poltrona dela. Rafael sentou ali, dormindo.
Só o papel não se explica.
No verso, na luz negra, a letra dela. Os seis nomes. Escritos anos antes.
Três mil bebês. Por que esses seis? Por que naquela noite?
Bianca guardou o chaveiro. Camila escreve com outra letra.
Matheus parou de jogar. A linha voltou ao pulso.
Lucas formatou o celular. A canção ficou.
Júlia guardou a meia. Por dentro, um nome bordado que não é o dela.
Rafael acorda todo dia às duas e quarenta e seis.
Caso encaminhado, não resolvido. O copo foi recolhido.
No papel, uma sétima linha que ninguém desenhou.
Atrás da parede, um envelope. Uruguaiana, mil novecentos e oitenta e seis. Mais seis bebês.
Se você já jogou e sentiu que alguém a mais estava na mesa, comente o seu caso.
```

### Roteiro completo com tempos

| Tempo | Fala (como é dita) | Legenda na tela (negrito = palavra vermelha) |
|---|---|---|
| 0:00.1 | Hoje você descobre quem é a Irma. | HOJE VOCÊ DESCOBRE QUEM É A **IRMA**. |
| 0:02.4 | E por que ela estava nos seis. | E POR QUE ELA ESTAVA NOS SEIS. |
| 0:05.0 | Eu sou do LIMIAR. | EU SOU DO **LIMIAR**. |
| 0:06.4 | Irma Seibel. Enfermeira do turno da noite na maternidade de São Borja. | IRMA SEIBEL. ENFERMEIRA DO TURNO DA NOITE NA **MATERNIDADE** DE SÃO BORJA. |
| 0:10.4 | Aposentada, morou naquela casa de campo. i, ésse no chaveiro. | APOSENTADA, MOROU NAQUELA CASA DE CAMPO. **I. S.** NO CHAVEIRO. |
| 0:13.8 | O avô da Bianca comprou a casa de um sobrinho dela. | O AVÔ DA BIANCA COMPROU A CASA DE UM SOBRINHO DELA. |
| 0:16.2 | Ela morreu lá, num inverno sem luz. Às duas e quarenta e sete. O relógio parou junto. | ELA MORREU LÁ, NUM INVERNO SEM LUZ. ÀS **02H47**. O RELÓGIO PAROU JUNTO. |
| 0:21.2 | A parede da foto: três mil bebês que ela fez nascer. Seis são eles. | A PAREDE DA FOTO: TRÊS MIL BEBÊS QUE ELA FEZ NASCER. **SEIS** SÃO ELES. |
| 0:26.0 | Rafael nasceu às duas e quarenta e sete, nas mãos dela. Daí o quarenta e sete. | RAFAEL NASCEU ÀS 02H47, NAS MÃOS DELA. DAÍ O **47**. |
| 0:29.4 | A meia amarela, ela tricotava para cada bebê. A linha vermelha, amarrava nas noites frias. | A MEIA AMARELA, ELA TRICOTAVA PARA CADA BEBÊ. A LINHA **VERMELHA**, AMARRAVA NAS NOITES FRIAS. |
| 0:35.0 | A canção do Lucas era a do berçário. Camila era o nome da filha que ela nunca teve. | A CANÇÃO DO LUCAS ERA A DO **BERÇÁRIO**. CAMILA ERA O NOME DA FILHA QUE ELA NUNCA TEVE. |
| 0:41.0 | Ela tá com frio. Rafael e Júlia. O primeiro e a última que ela pegou no colo, daquela mesa. | ELA TÁ COM FRIO. RAFAEL E JÚLIA. O **PRIMEIRO** E A ÚLTIMA QUE ELA PEGOU NO COLO, DAQUELA MESA. |
| 0:47.0 | A cadeira vazia ficava onde era a poltrona dela. Rafael sentou ali, dormindo. | A CADEIRA VAZIA FICAVA ONDE ERA A **POLTRONA** DELA. RAFAEL SENTOU ALI, DORMINDO. |
| 0:52.0 | Só o papel não se explica. | SÓ O **PAPEL** NÃO SE EXPLICA. |
| 0:53.8 | No verso, na luz negra, a letra dela. Os seis nomes. Escritos anos antes. | NO VERSO, NA LUZ NEGRA, A LETRA DELA. OS SEIS NOMES. ESCRITOS ANOS **ANTES**. |
| 0:59.0 | Três mil bebês. Por que esses seis? Por que naquela noite? | TRÊS MIL BEBÊS. POR QUE ESSES **SEIS**? POR QUE NAQUELA NOITE? |
| 1:03.0 | Bianca guardou o chaveiro. Camila escreve com outra letra. | BIANCA GUARDOU O CHAVEIRO. CAMILA ESCREVE COM OUTRA **LETRA**. |
| 1:06.0 | Matheus parou de jogar. A linha voltou ao pulso. | MATHEUS PAROU DE JOGAR. A LINHA **VOLTOU** AO PULSO. |
| 1:08.8 | Lucas formatou o celular. A canção ficou. | LUCAS FORMATOU O CELULAR. A CANÇÃO **FICOU**. |
| 1:11.0 | Júlia guardou a meia. Por dentro, um nome bordado que não é o dela. | JÚLIA GUARDOU A MEIA. POR DENTRO, UM NOME BORDADO QUE **NÃO** É O DELA. |
| 1:15.0 | Rafael acorda todo dia às duas e quarenta e seis. | RAFAEL ACORDA TODO DIA ÀS **02H46**. |
| 1:17.0 | Caso encaminhado, não resolvido. O copo foi recolhido. | CASO ENCAMINHADO, NÃO **RESOLVIDO**. O COPO FOI RECOLHIDO. |
| 1:19.6 | No papel, uma sétima linha que ninguém desenhou. | NO PAPEL, UMA **SÉTIMA** LINHA QUE NINGUÉM DESENHOU. |
| 1:21.4 | Atrás da parede, um envelope. Uruguaiana, mil novecentos e oitenta e seis. Mais seis bebês. | ATRÁS DA PAREDE, UM ENVELOPE. **URUGUAIANA**, 1986. MAIS SEIS BEBÊS. |
| 1:24.4 | Se você já jogou e sentiu que alguém a mais estava na mesa, comente o seu caso. | SE VOCÊ JÁ JOGOU E SENTIU QUE ALGUÉM A MAIS ESTAVA NA MESA, **COMENTE** O SEU CASO. |

### Mapa de cenas (o que aparece na tela)

| Início | Cena | Cor | O que mostrar |
|---|---|---|---|
| 0:00.0 | margem_irma | branco estourado / dessaturado | Close do nome IRMA escrito à mão, letra cursiva antiga, na margem do papel. Palavra gigante na tela: **IRMA**. |
| 0:01.0 | parede_bebes | branco estourado / dessaturado | A parede da casa: centenas de fotos pequenas de bebês recém-nascidos. Palavra gigante na tela: **QUEM**. |
| 0:02.0 | poltrona | azul frio | Poltrona antiga de tecido, vazia, no canto da sala, onde hoje fica a cadeira vazia. Palavra gigante na tela: **É**. |
| 0:03.0 | relogio | vermelho | Relógio de parede antigo da cozinha, parado em 02h47. Palavra gigante na tela: **02H47**. |
| 0:04.0 | meia_janela | neutro (só a meia amarela tem cor) | Meia de bebê amarela de lã no parapeito da janela. Palavra gigante na tela: **SEIS**. |
| 0:05.0 | narrador:1 | azul frio | **NARRADOR na tela**, centralizado. Luz: fundo de corredor escuro com luz azulada. Expressões: neutro. |
| 0:06.4 | cracha | azul frio | Crachá antigo de hospital: 'Irma Seibel, Enfermagem, Turno da Noite, Maternidade de São Borja'. |
| 0:10.4 | casa_dia | azul frio | A casa de campo de dia, abandonada, mato alto, céu cinza. |
| 0:16.2 | relogio_escuro | azul frio | O mesmo relógio parado em 02h47, num cômodo escuro e vazio. |
| 0:21.2 | parede_alfinetes | azul frio | A parede de fotos de bebês com seis fotos marcadas por alfinetes vermelhos. |
| 0:26.0 | camisa_certidao | azul frio | A camisa 47 ao lado da certidão de nascimento com 02h47. |
| 0:29.4 | cesta_meias | neutro (só a meia amarela tem cor) | Cesta de vime cheia de meias amarelas de bebê tricotadas à mão. |
| 0:32.4 | novelo | vermelho | Novelo de lã vermelha com agulhas de tricô. |
| 0:35.0 | narrador:2 | vermelho | **NARRADOR na tela**, centralizado. Luz: luz vermelha vindo de uma porta à direita. Expressões: neutro, depois calmo (+3.6s). |
| 0:41.0 | maos_bebe | vermelho | Mãos de uma enfermeira idosa segurando um recém-nascido enrolado num cobertor. |
| 0:47.0 | poltrona | vermelho | Poltrona antiga de tecido, vazia, no canto da sala, onde hoje fica a cadeira vazia. |
| 0:52.0 | narrador:3 | branco estourado / dessaturado | **NARRADOR na tela**, centralizado. Luz: fundo branco, só a silhueta preta e os olhos vermelhos acesos. Expressões: neutro. |
| 0:54.6 | luz_negra | neutro (só a meia amarela tem cor) | O verso do papel sob luz negra (UV): seis nomes brilhando em letra cursiva antiga. |
| 0:59.0 | parede_rapida | branco estourado / dessaturado | Zoom rápido pela parede de fotos de bebês, muitas fotos passando. |
| 1:03.0 | chaveiro | branco estourado / dessaturado | Chaveiro antigo com plaquinha de metal gasta gravada 'I. S.'. |
| 1:06.0 | pulso_linha | branco estourado / dessaturado | Close de um pulso com uma linha vermelha amarrada. |
| 1:08.8 | celular_formata | branco estourado / dessaturado | Tela de celular formatando, barra de progresso, e a canção continua tocando. |
| 1:11.0 | meia_bordado | neutro (só a meia amarela tem cor) | Interior da meia amarela com um nome bordado à mão. |
| 1:15.0 | despertador | vermelho | Despertador digital marcando 02:46 no escuro. |
| 1:17.0 | narrador:4 | vermelho | **NARRADOR na tela**, centralizado. Luz: corredor tingido de vermelho, rosto na sombra. Expressões: neutro, depois malicia (+1.8s). |
| 1:19.6 | setima_linha | vermelho | O papel do jogo com uma sétima linha na margem, vazia, que ninguém desenhou. |
| 1:21.4 | envelope | neutro (só a meia amarela tem cor) | Envelope velho atrás da parede: 'Uruguaiana, 1986', com seis fotos de bebês. |
| 1:24.4 | narrador:5 | preto | **NARRADOR na tela**, centralizado. Luz: fundo preto total, estilo gravação REC. Expressões: neutro, depois sorriso_largo (+1.6s). |
| 1:27.0 | flash | preto | Flash branco de 3 quadros (susto). |
| 1:27.1 | susto_novelo | neutro (só a meia amarela tem cor) | Susto final: poltrona vazia balançando, um novelo de lã rolando no chão. |
| 1:27.9 | cartela | preto | Cartela preta com texto branco: 'Obra de ficção. Nomes e fatos inventados. Não reproduza o jogo.' |

**Música:** tiktok_30s.mp3 de 0:00.0 a 0:52.0 (trecho da faixa a partir de 12s); tiktok_106s.mp3 de 0:52.0 a 1:27.0 (trecho da faixa a partir de 70s). Volume médio baixo (cerca de -31 dBFS), abaixando quando a voz fala.  
**Efeitos:** estatica em 1:21.4; flash + estalo no susto final.  
**Capa:** fundo 'estrada', faixa 'SÃO BORJA | PARTE 3', título QUEM / É A / **IRMA**, rodapé 'O SEXTO NOME ESTAVA EM TODOS'.
