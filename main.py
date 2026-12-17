from tkinter import filedialog, messagebox

import customtkinter as ctk
from PIL import Image

from lt import CAMINHO_LULA, LulaTransform

TAMANHO = (260, 260)
TIPOS = [("Imagens", "*.png *.jpg *.jpeg *.bmp *.webp")]


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Lula Transform")
        self.resizable(False, False)
        self.resultado = None

        # lula + imagem selecionada = imagem modificada
        #acho que representa bem a ideia doq o projeto faz
        self.quadro_lula = self.criar_quadro(0, "Lula")
        self.criar_sinal(1, "+")
        self.quadro_ref = self.criar_quadro(2, "Imagem selecionada")
        self.criar_sinal(3, "=")
        self.quadro_res = self.criar_quadro(4, "Imagem modificada")

        botoes = ctk.CTkFrame(self, fg_color="transparent")
        botoes.grid(row=2, column=0, columnspan=5, pady=(5, 20))

        ctk.CTkButton(botoes, text="Selecionar imagem",
                      command=self.selecionar).pack(side="left", padx=10)
        self.botao_salvar = ctk.CTkButton(botoes, text="Salvar resultado",
                                          command=self.salvar, state="disabled")
        self.botao_salvar.pack(side="left", padx=10)

        if CAMINHO_LULA.exists():
            self.mostrar(self.quadro_lula, Image.open(CAMINHO_LULA))
        else:
            self.quadro_lula.configure(text="lula.jpg não encontrado")

    def criar_quadro(self, coluna, titulo):
        ctk.CTkLabel(self, text=titulo, font=ctk.CTkFont(size=15, weight="bold")).grid(
            row=0, column=coluna, padx=10, pady=(20, 5))
        quadro = ctk.CTkLabel(self, text="—", width=TAMANHO[0], height=TAMANHO[1],
                              fg_color=("gray85", "gray20"), corner_radius=8)
        quadro.grid(row=1, column=coluna, padx=10, pady=10)
        return quadro

    def criar_sinal(self, coluna, sinal):
        ctk.CTkLabel(self, text=sinal, font=ctk.CTkFont(size=34, weight="bold")).grid(
            row=1, column=coluna)

    def mostrar(self, quadro, imagem):
        foto = ctk.CTkImage(light_image=imagem, dark_image=imagem, size=TAMANHO)
        quadro.configure(image=foto, text="")
        quadro.foto = foto  # mantém a referência para a imagem não sumir

    def selecionar(self):
        caminho = filedialog.askopenfilename(title="Escolha uma imagem", filetypes=TIPOS)
        if not caminho:
            return
        try:
            transformacao = LulaTransform(caminho)
            referencia = transformacao.carregar(caminho, 200, 200)
        except (OSError, ValueError) as erro:
            messagebox.showerror("Erro", f"Não foi possível gerar a imagem:\n{erro}")
            return
        self.resultado = transformacao.resultado
        self.mostrar(self.quadro_ref, referencia)
        self.mostrar(self.quadro_res, self.resultado)
        self.botao_salvar.configure(state="normal")

    def salvar(self):
        caminho = filedialog.asksaveasfilename(
            title="Salvar resultado", defaultextension=".png",
            initialfile="resultado_lula.png", filetypes=[("PNG", "*.png")])
        if not caminho:
            return
        try:
            self.resultado.save(caminho)
        except (OSError, ValueError) as erro:
            messagebox.showerror("Erro", f"Não foi possível salvar:\n{erro}")


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    App().mainloop()