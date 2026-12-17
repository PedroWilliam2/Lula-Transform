from pathlib import Path

import numpy as np
#seria feito sem o numpy mas como demorava 323213827 bilhoes de anos eu descobri que o numpy tem um algotimo que já faz isso então fds vai de numpy memo
from PIL import Image, ImageDraw, ImageOps

PASTA = Path(__file__).resolve().parent
CAMINHO_LULA = PASTA / "lula.jpg"

# Recorte invisível: contornos (x, y de 0 a 1) traçados em cima da lula.jpg
# Se trocar a foto do Lula, estes pontos precisam ser refeitos
CHAPEU = [(.04,.29), (.10,.24), (.19,.21), (.27,.20), (.31,.11), (.38,.065), (.46,.05),
          (.57,.055), (.66,.09), (.72,.15), (.76,.24), (.87,.28), (.95,.33), (.95,.37),
          (.90,.42), (.82,.45), (.73,.45), (.50,.30), (.22,.38), (.15,.39), (.08,.35)]
ROSTO = [(.22,.29), (.50,.24), (.74,.29), (.80,.38), (.76,.46), (.72,.53), (.68,.60),
         (.57,.67), (.50,.69), (.40,.66), (.31,.57), (.27,.50), (.20,.43), (.19,.37)]
CORPO = [(0,.70), (.12,.66), (.25,.61), (.31,.58), (.50,.66), (.69,.57), (.76,.62),
         (.90,.65), (1,.68), (1,1), (0,1)]
PESO_COR = 1.2


class LulaTransform:
    def __init__(self, origem):
        # origem: caminho do arquivo OU imagem do Pillow (ex.: o desenho feito na memória)

        # 1. Carrega e força AMBAS as imagens a terem o mesmo número exato de pixels
        largura, altura = 200, 200
        img_lula = self.carregar(CAMINHO_LULA, largura, altura)
        img_ref = self.carregar(origem, largura, altura)
        self.referencia = img_ref

        pixels_lula = np.array(img_lula, dtype=np.float32).reshape(-1, 3)
        pixels_ref = np.array(img_ref, dtype=np.float32).reshape(-1, 3)
        novos_pixels = np.empty_like(pixels_lula)

        # 2. Recorte invisível: separa quem é Lula e quem é fundo
        mascara, prioridade = self.criar_recorte(largura, altura)
        indices_lula = np.flatnonzero(mascara)
        indices_lula = indices_lula[np.argsort(prioridade[indices_lula], kind="stable")]  # rosto e chapéu, depois corpo
        indices_fundo = np.flatnonzero(~mascara)

        # 3. O Lula escolhe primeiro, pegando os pixels de COR mais parecida
        usados = self.preencher_lula(pixels_lula, pixels_ref, indices_lula, novos_pixels)

        # 4. O fundo recebe o que sobrou, encaixado do mais escuro ao mais claro
        sobras = pixels_ref[~usados]
        sobras = sobras[np.argsort(self.calcular_brilho(sobras))]
        ordem_fundo = indices_fundo[np.argsort(self.calcular_brilho(pixels_lula[indices_fundo]))]
        novos_pixels[ordem_fundo] = sobras

        # 5. Guarda o resultado (quem usa a classe decide onde salvar)
        cor_final = novos_pixels.astype(np.uint8).reshape(altura, largura, 3)
        self.resultado = Image.fromarray(cor_final)

    def criar_recorte(self, largura, altura):
        # Pinta cada parte com um número: 1 rosto, 2 chapéu, 3 corpo
        mapa = Image.new("L", (largura, altura), 0)
        desenho = ImageDraw.Draw(mapa)
        for numero, contorno in ((3, CORPO), (2, CHAPEU), (1, ROSTO)):
            desenho.polygon([(x * largura, y * altura) for x, y in contorno], fill=numero)

        partes = np.array(mapa).ravel()
        prioridade = partes.astype(np.float32)

        # Rosto e chapéu escolhem misturados, para um não gastar os tons de pele antes do outro
        topo = (partes == 1) | (partes == 2)
        prioridade[topo] = 1 + np.random.default_rng(0).random(topo.sum()) * 0.5
        return partes > 0, prioridade

    def preencher_lula(self, pixels_lula, pixels_ref, indices, novos_pixels):
        alvo = self.separar_cor(pixels_lula)
        fonte = self.separar_cor(pixels_ref)

        # Agrupa cores parecidas da referência, guardando a MÉDIA e o ESTOQUE de cada grupo
        _, grupo = np.unique((fonte // 6).astype(np.int32), axis=0, return_inverse=True)
        grupo = grupo.ravel()
        estoque = np.bincount(grupo)
        media = np.stack([np.bincount(grupo, fonte[:, c]) for c in range(3)], axis=1) / estoque[:, None]
        membros = np.split(np.argsort(grupo, kind="stable"), np.cumsum(estoque)[:-1])

        usados = np.zeros(len(pixels_ref), dtype=bool)
        for i in indices:
            melhor = np.argmin(np.sum((media - alvo[i]) ** 2, axis=1))
            estoque[melhor] -= 1
            escolhido = membros[melhor][estoque[melhor]]
            usados[escolhido] = True
            novos_pixels[i] = pixels_ref[escolhido]
            if estoque[melhor] == 0:
                media[melhor] = np.inf  # acabou o estoque dessa cor
        return usados

    def separar_cor(self, rgb_array):
        # Separa brilho e cor; PESO_COR define o quanto a cor importa
        brilho = self.calcular_brilho(rgb_array)
        azul = (rgb_array[:, 2] - brilho) * 0.564 * PESO_COR
        vermelho = (rgb_array[:, 0] - brilho) * 0.713 * PESO_COR
        return np.stack([brilho, azul, vermelho], axis=1)

    def carregar(self, origem, largura, altura):
        # Aceita caminho ou imagem já carregada; exif_transpose evita foto de celular deitada
        img = origem if isinstance(origem, Image.Image) else Image.open(origem)
        img = ImageOps.exif_transpose(img).convert("RGB")
        return img.resize((largura, altura), Image.Resampling.LANCZOS)

    def calcular_brilho(self, rgb_array):
        # Calcula o brilho percebido pelo olho humano (mais fiel para ordenar claro/escuro)
        return 0.299 * rgb_array[:, 0] + 0.587 * rgb_array[:, 1] + 0.114 * rgb_array[:, 2]
