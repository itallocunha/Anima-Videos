"""LIMIAR — caso São Borja ("O Sexto Nome"), série de 3 reels verticais.

    python projetos/limiar/sao_borja.py 1      (Parte 1: A Noite)
    python projetos/limiar/sao_borja.py 2      (Parte 2: Os Dias Depois)
    python projetos/limiar/sao_borja.py 3      (Parte 3: Irma)

Mesmo motor dos reels anteriores (reel_copo.py). As cenas novas (casa de campo, velas, camisa 47,
meia amarela, parede de bebês, câmera noturna, crachá, luz negra etc.) são desenhadas aqui.
No gancho (0 a 6 s) a palavra grande de cada corte vem do mapa de cortes do roteiro.
Música: as faixas de sons/musicas/, em loop.
"""
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import reel_sentado as R3  # noqa: E402  (traz o motor e as cenas dos Arquivos 001 e 002)
import cv2  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

RC, R2 = R3.RC, R3.R2
E, RT, S, L = RC.E, RC.RT, RC.S, RC.L
W, H, FPS = RC.W, RC.H, RC.FPS
CURSIVA = RC.RAIZ / "assets" / "fontes" / "Meddon.ttf"
AMARELO = (222, 190, 62)
CARTELA = "Obra de ficção. Nomes e fatos inventados. Não reproduza o jogo."
NOMES = ["BIANCA", "RAFAEL", "JÚLIA", "MATHEUS", "CAMILA"]

# =============================== roteiros ===============================
# FALAS: (início, texto). *palavra* = vermelha; [EXIBE|fala] = a legenda mostra EXIBE.
# PLANOS: (início, imagem, cor, hit, palavra do gancho). Cor "neutro" mantém o amarelo da meia.

PARTES = {
    1: {
        "titulo": "São Borja | O Sexto Nome, Parte 1: A Noite",
        "total": 88.0, "musica": [("tiktok_30s.mp3", 0.0, 0.0, 58.0), ("tiktok_106s.mp3", 58.0, 0.0, 83.0)],
        "falas": [
            (0.1, "Seis jovens. Uma noite sem luz."), (2.6, "E um nome que nenhum deles *escreveu*."),
            (6.0, "Eu sou do *LIMIAR*."), (7.6, "Este caso é de São Borja, interior do Rio Grande do Sul."),
            (11.0, "Junho. A noite mais *fria* do ano."), (13.4, "Uma casa de campo do avô da Bianca."),
            (16.0, "Bianca, dezoito. Chamou todo mundo."),
            (18.0, "Rafael, dezenove. O cético. Camisa de futebol número [*47*|quarenta e sete]."),
            (22.0, "Júlia, dezesseis. A mais nova. Prima da Bianca."),
            (25.0, "Matheus, dezoito. Fazia as perguntas. Linha *vermelha* no pulso desde criança."),
            (29.0, "Camila, dezessete. Fez o papel numa folha que achou na *gaveta* da cozinha."),
            (34.0, "E o Lucas, dezessete. Não jogou. *Filmou* tudo."),
            (37.0, "Às onze, o temporal derrubou a luz. Seis cadeiras. Cinco *ocupadas*."),
            (41.0, "Às [01H58|uma e cinquenta e oito], o Lucas tirou uma foto com flash."),
            (44.2, "Atrás deles, uma parede cheia de fotos *pequenas*."),
            (47.0, "A Júlia achou uma *meia* de bebê amarela na janela. Deixou lá."),
            (52.0, "Camila escreveu na margem os cinco nomes de quem jogava."),
            (55.4, "Ela jura: o papel estava em *branco*."),
            (58.0, "Às [*02H47*|duas e quarenta e sete], o copo se mexeu pela primeira vez."),
            (62.0, "Na cozinha, um relógio *parado* há anos. Marcando [02H47|duas e quarenta e sete]."),
            (65.0, "Júlia e Rafael falaram juntos. A mesma frase."), (67.4, "Ela tá com *frio*."),
            (69.0, "O copo correu. A vela *apagou*."),
            (71.0, "Na luz da lanterna, a meia amarela estava no *centro* do papel."),
            (75.0, "E na margem não havia cinco nomes. Havia *seis*."),
            (78.0, "O sexto, à mão, em letra antiga. *Irma*."),
            (81.0, "Ninguém ali conhece uma Irma."),
        ],
        "planos": [
            (0, "mesa_velas", "azul", 1, "SEIS"), (1, "temporal", "azul", 1, "SEM LUZ"),
            (2, "margem_borrada", "azul", 1, "UM NOME"), (3, "copo_vela", "vermelho", 1, "NINGUÉM"),
            (4, "lapis", "vermelho", 1, "ESCREVEU"), (5, "relogio", "vermelho", 1, "02H47"),
            (6, "narrador:1", "azul", 1, ""),
            (11, "estrada_casa", "azul", 0, ""), (16, "velas_acende", "azul", 1, ""), (18, "camisa47", "azul", 0, ""),
            (22, "mochila", "azul", 0, ""), (25, "pulso_linha", "vermelho", 1, ""), (29, "gaveta", "azul", 0, ""),
            (34, "narrador:2", "azul", 1, ""),
            (37, "cadeiras_seis", "azul", 0, ""), (41, "flash_parede", "branco", 1, ""), (47, "meia_janela", "neutro", 0, ""),
            (52, "narrador:3", "vermelho", 1, ""),
            (58, "copo_desliza", "vermelho", 1, ""), (62, "relogio", "vermelho", 0, ""),
            (65, "narrador:4", "vermelho", 1, ""),
            (69, "vela_apaga", "branco", 1, ""), (71, "meia_centro", "neutro", 1, ""), (75, "margem_seis", "branco", 1, ""),
            (78, "narrador:5", "branco", 1, ""),
            (81, "narrador:6", "preto", 1, ""),
            (83, "flash", "preto", 1, ""), (83 + 3 / FPS, "susto_poltrona", "neutro", 1, ""), (83.9, "cartela", "preto", 0, ""),
        ],
        "clipes": {
            1: {"luz": "azul", "expr": [(0, "neutro")]},
            2: {"luz": "azul", "expr": [(0, "neutro"), (1.6, "malicia")]},
            3: {"luz": "sombra_vermelha", "expr": [(0, "neutro"), (3.2, "sorriso_pequeno")]},
            4: {"luz": "porta_vermelha", "expr": [(0, "surpreso"), (2.2, "neutro")]},
            5: {"luz": "silhueta_branca", "expr": [(0, "neutro")]},
            6: {"luz": "rec", "expr": [(0, "neutro"), (1.0, "sorriso_largo")]},
        },
        "sons": [("raspar", 58.2, 2.4), ("vela", 69.0, 1.0)],
        "capa": {"fundo": "porta", "kicker": "SÃO BORJA | PARTE 1",
                 "titulo": [("UM NOME", 0), ("QUE NINGUÉM", 0), ("ESCREVEU", 1)], "rodape": "QUEM É IRMA?"},
    },
    2: {
        "titulo": "São Borja | O Sexto Nome, Parte 2: Os Dias Depois",
        "total": 89.0, "musica": [("tiktok_106s.mp3", 0.0, 40.0, 60.0), ("tiktok_30s.mp3", 60.0, 0.0, 85.0)],
        "falas": [
            (0.1, "Ninguém conhecia a Irma."), (1.9, "Então como a Irma conhecia os *seis*?"),
            (6.0, "Eu sou do *LIMIAR*."), (7.4, "São Borja, os três dias depois do jogo."),
            (10.0, "Dia um. Bianca devolveu a chave da casa ao avô."),
            (13.2, "No chaveiro, uma plaquinha gasta. [*I. S.*|i, ésse]."),
            (16.0, "Lucas acordou com o celular tocando uma canção de *ninar*."),
            (19.4, "Às [02H47|duas e quarenta e sete]. Ele nunca baixou essa música."),
            (22.0, "A mãe dele reconheceu. Uma enfermeira cantava isso no *berçário*, na noite em que ele nasceu."),
            (28.0, "Dia dois. A meia amarela apareceu na mochila da Júlia."),
            (31.2, "A mesma *lã* do cobertor que ela tem desde bebê."),
            (34.0, "A linha vermelha do Matheus sumiu do pulso."),
            (36.4, "Apareceu amarrada no *copo* do jogo. O copo tinha ficado na casa."),
            (40.0, "Camila perguntou à mãe quem escolheu o nome dela. Uma *enfermeira*."),
            (44.0, "Dia três. O grupo *rachou*."),
            (46.0, "Bianca e Camila querem esquecer. Lucas e Júlia querem saber. Matheus quer jogar de novo."),
            (51.0, "E o Rafael parou de *responder*."),
            (53.0, "A última mensagem chegou às [02H47|duas e quarenta e sete]."),
            (55.4, "A certidão de nascimento dele. Hora do parto: [*02H47*|duas e quarenta e sete]."),
            (58.0, "Agora a *prova*."), (59.2, "A foto do flash, [01H58|uma e cinquenta e oito]. Antes de alguém tocar no copo."),
            (63.0, "Camila jura que o papel estava em branco. Na foto, a margem já tem *seis* nomes."),
            (68.0, "E a parede atrás deles? São fotos de *bebês*. Centenas."),
            (71.6, "Quem guarda bebê dos outros na parede?"),
            (74.0, "Na terceira noite, Matheus voltou sozinho à casa. Deixou uma *câmera* ligada."),
            (78.0, "[02H47|Duas e quarenta e sete]. A porta abre. É o Rafael. *Descalço*. Senta na cadeira vazia."),
            (82.0, "No dia seguinte, ele jura que dormiu em *casa*."),
        ],
        "planos": [
            (0, "margem_irma", "branco", 1, "IRMA"), (1, "celulares", "azul", 1, "SEIS"),
            (2, "meia_mochila", "neutro", 1, "CONHECIA"), (3, "copo_linha", "vermelho", 1, "VOCÊ"),
            (4, "celular_0247", "vermelho", 1, "02H47"), (5, "cadeira_vazia_escura", "vermelho", 1, "QUEM"),
            (6, "narrador:1", "azul", 1, ""),
            (10, "chaveiro", "azul", 1, ""), (16, "celular_0247", "azul", 0, ""), (22, "bercario", "azul", 0, ""),
            (28, "meia_cobertor", "neutro", 1, ""), (34, "copo_linha", "vermelho", 0, ""), (40, "certidao_gaveta", "azul", 0, ""),
            (44, "narrador:2", "vermelho", 1, ""),
            (46, "mensagens", "azul", 0, ""),
            (51, "narrador:3", "vermelho", 1, ""),
            (55, "certidao", "vermelho", 1, ""),
            (58, "narrador:4", "azul", 1, ""),
            (61, "flash_parede", "branco", 0, ""), (63, "margem_seis", "branco", 1, ""), (68, "parede_bebes", "branco", 1, ""),
            (74, "camera_tripe", "vermelho", 0, ""), (78, "noturna", "neutro", 1, ""), (80.4, "pes_noturna", "neutro", 1, ""),
            (82, "narrador:5", "preto", 1, ""),
            (85, "flash", "preto", 1, ""), (85 + 3 / FPS, "susto_sentado", "neutro", 1, ""), (85.9, "cartela", "preto", 0, ""),
        ],
        "clipes": {
            1: {"luz": "azul", "expr": [(0, "neutro"), (1.2, "malicia")]},
            2: {"luz": "sombra_vermelha", "expr": [(0, "neutro")]},
            3: {"luz": "porta_vermelha", "expr": [(0, "neutro"), (1.6, "raiva")]},
            4: {"luz": "azul", "expr": [(0, "sorriso_pequeno")]},
            5: {"luz": "rec", "expr": [(0, "neutro"), (1.8, "sorriso_largo")]},
        },
        "sons": [("vibra", 16.2, 0), ("vibra", 4.0, 0), ("porta", 78.2, 1.6)],
        "capa": {"fundo": "arquivo", "kicker": "SÃO BORJA | PARTE 2",
                 "titulo": [("ELA", 0), ("CONHECIA", 0), ("OS SEIS", 1)], "rodape": "ÀS 02H47 ELE VOLTOU"},
    },
    3: {
        "titulo": "São Borja | O Sexto Nome, Parte 3: Irma",
        "total": 90.0, "musica": [("tiktok_30s.mp3", 0.0, 12.0, 52.0), ("tiktok_106s.mp3", 52.0, 70.0, 87.0)],
        "falas": [
            (0.1, "Hoje você descobre quem é a *Irma*."), (2.4, "E por que ela estava nos seis."),
            (5.0, "Eu sou do *LIMIAR*."),
            (6.4, "Irma Seibel. Enfermeira do turno da noite na *maternidade* de São Borja."),
            (10.4, "Aposentada, morou naquela casa de campo. [*I. S.*|i, ésse] no chaveiro."),
            (13.8, "O avô da Bianca comprou a casa de um sobrinho dela."),
            (16.2, "Ela morreu lá, num inverno sem luz. Às [*02H47*|duas e quarenta e sete]. O relógio parou junto."),
            (21.2, "A parede da foto: três mil bebês que ela fez nascer. *Seis* são eles."),
            (26.0, "Rafael nasceu às [02H47|duas e quarenta e sete], nas mãos dela. Daí o [*47*|quarenta e sete]."),
            (29.4, "A meia amarela, ela tricotava para cada bebê. A linha *vermelha*, amarrava nas noites frias."),
            (35.0, "A canção do Lucas era a do *berçário*. Camila era o nome da filha que ela nunca teve."),
            (41.0, "Ela tá com frio. Rafael e Júlia. O *primeiro* e a última que ela pegou no colo, daquela mesa."),
            (47.0, "A cadeira vazia ficava onde era a *poltrona* dela. Rafael sentou ali, dormindo."),
            (52.0, "Só o *papel* não se explica."),
            (53.8, "No verso, na luz negra, a letra dela. Os seis nomes. Escritos anos *antes*."),
            (59.0, "Três mil bebês. Por que esses *seis*? Por que naquela noite?"),
            (63.0, "Bianca guardou o chaveiro. Camila escreve com outra *letra*."),
            (66.0, "Matheus parou de jogar. A linha *voltou* ao pulso."),
            (68.8, "Lucas formatou o celular. A canção *ficou*."),
            (71.0, "Júlia guardou a meia. Por dentro, um nome bordado que *não* é o dela."),
            (75.0, "Rafael acorda todo dia às [*02H46*|duas e quarenta e seis]."),
            (77.0, "Caso encaminhado, não *resolvido*. O copo foi recolhido."),
            (79.6, "No papel, uma *sétima* linha que ninguém desenhou."),
            (81.4, "Atrás da parede, um envelope. [*URUGUAIANA*|Uruguaiana], [1986|mil novecentos e oitenta e seis]. Mais seis bebês."),
            (84.4, "Se você já jogou e sentiu que alguém a mais estava na mesa, *comente* o seu caso."),
        ],
        "planos": [
            (0, "margem_irma", "branco", 1, "IRMA"), (1, "parede_bebes", "branco", 1, "QUEM"),
            (2, "poltrona", "azul", 1, "É"), (3, "relogio", "vermelho", 1, "02H47"), (4, "meia_janela", "neutro", 1, "SEIS"),
            (5, "narrador:1", "azul", 1, ""),
            (6.4, "cracha", "azul", 0, ""), (10.4, "casa_dia", "azul", 1, ""), (16.2, "relogio_escuro", "azul", 0, ""),
            (21.2, "parede_alfinetes", "azul", 1, ""), (26, "camisa_certidao", "azul", 0, ""), (29.4, "cesta_meias", "neutro", 1, ""),
            (32.4, "novelo", "vermelho", 0, ""),
            (35, "narrador:2", "vermelho", 1, ""),
            (41, "maos_bebe", "vermelho", 1, ""), (47, "poltrona", "vermelho", 0, ""),
            (52, "narrador:3", "branco", 1, ""),
            (54.6, "luz_negra", "neutro", 1, ""), (59, "parede_rapida", "branco", 1, ""),
            (63, "chaveiro", "branco", 1, ""), (66, "pulso_linha", "branco", 0, ""), (68.8, "celular_formata", "branco", 1, ""),
            (71, "meia_bordado", "neutro", 1, ""), (75, "despertador", "vermelho", 1, ""),
            (77, "narrador:4", "vermelho", 1, ""),
            (79.6, "setima_linha", "vermelho", 1, ""), (81.4, "envelope", "neutro", 1, ""),
            (84.4, "narrador:5", "preto", 1, ""),
            (87, "flash", "preto", 1, ""), (87 + 3 / FPS, "susto_novelo", "neutro", 1, ""), (87.9, "cartela", "preto", 0, ""),
        ],
        "clipes": {
            1: {"luz": "azul", "expr": [(0, "neutro")]},
            2: {"luz": "porta_vermelha", "expr": [(0, "neutro"), (3.6, "calmo")]},
            3: {"luz": "silhueta_branca", "expr": [(0, "neutro")]},
            4: {"luz": "sombra_vermelha", "expr": [(0, "neutro"), (1.8, "malicia")]},
            5: {"luz": "rec", "expr": [(0, "neutro"), (1.6, "sorriso_largo")]},
        },
        "sons": [("estatica", 81.4, 0.5)],
        "capa": {"fundo": "estrada", "kicker": "SÃO BORJA | PARTE 3",
                 "titulo": [("QUEM", 0), ("É A", 0), ("IRMA", 1)], "rodape": "O SEXTO NOME ESTAVA EM TODOS"},
    },
}

