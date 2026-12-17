from tkinter import colorchooser

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageTk

LADO = 200      
ZOOM = 3       
BRANCO = (255, 255, 255)
MAX_CORES_USADAS = 20
MAX_DESFAZER = 30


class Desenhar(ctk.CTkToplevel):
    """Janela de desenho. O desenho vive na memória como uma imagem do Pillow
    (200x200, RGB). Ao clicar em "Usar desenho", chama ao_concluir(imagem)."""

    def __init__(self, master, ao_concluir, imagem_inicial=None):
        super().__init__(master)
        self.title("Desenhar imagem")
        self.resizable(False, False)
        self.ao_concluir = ao_concluir

        # Desenho em memória (nada é salvo em disco)
        if imagem_inicial is not None:
            self.imagem = imagem_inicial.convert("RGB").resize((LADO, LADO))
        else:
            self.imagem = Image.new("RGB", (LADO, LADO), BRANCO)
        self.pincel = ImageDraw.Draw(self.imagem)

        self.cor = (0, 0, 0)
        self.ferramenta = "lapis"
        self.cores_usadas = []
        self.historico = []
        self.ultimo = None
        self.botoes_ferramenta = {}

        self.montar_painel()
        self.montar_tela()
        self.registrar_cor(self.cor)

        self.bind("<Control-z>", lambda e: self.desfazer())
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.after(150, self.prender_foco)

    # ---------- interface ----------
    def montar_painel(self):
        painel = ctk.CTkFrame(self, width=210)
        painel.grid(row=0, column=0, padx=(15, 5), pady=15, sticky="ns")

        ctk.CTkLabel(painel, text="Ferramentas", font=ctk.CTkFont(weight="bold")).pack(pady=(12, 4))
        for chave, texto in (("lapis", "Lápis"), ("borracha", "Borracha"),
                             ("balde", "Balde"), ("conta_gotas", "Conta-gotas")):
            botao = ctk.CTkButton(painel, text=texto, width=170,
                                  command=lambda c=chave: self.escolher_ferramenta(c))
            botao.pack(pady=3, padx=15)
            self.botoes_ferramenta[chave] = botao

        ctk.CTkLabel(painel, text="Tamanho do pincel").pack(pady=(12, 0))
        self.rotulo_tamanho = ctk.CTkLabel(painel, text="4")
        self.rotulo_tamanho.pack()
        self.tamanho = ctk.CTkSlider(painel, from_=1, to=30, number_of_steps=29, width=170,
                                     command=lambda v: self.rotulo_tamanho.configure(text=str(int(v))))
        self.tamanho.set(4)
        self.tamanho.pack(padx=15)

        ctk.CTkLabel(painel, text="Cor atual", font=ctk.CTkFont(weight="bold")).pack(pady=(14, 4))
        self.amostra = ctk.CTkButton(painel, text="Escolher cor...", width=170, command=self.escolher_cor)
        self.amostra.pack(padx=15)

        ctk.CTkLabel(painel, text="Cores já usadas").pack(pady=(14, 4))
        self.grade_cores = ctk.CTkFrame(painel, fg_color="transparent")
        self.grade_cores.pack(padx=10)

        ctk.CTkButton(painel, text="Desfazer (Ctrl+Z)", width=170, fg_color="gray40",
                      command=self.desfazer).pack(pady=(16, 3), padx=15)
        ctk.CTkButton(painel, text="Limpar tela", width=170, fg_color="gray40",
                      command=self.limpar).pack(pady=3, padx=15)
        ctk.CTkButton(painel, text="Usar desenho", width=170, fg_color="#2e8b57", hover_color="#236b43",
                      command=self.concluir).pack(pady=(16, 15), padx=15)

        self.escolher_ferramenta("lapis")

    def montar_tela(self):
        self.tela = ctk.CTkCanvas(self, width=LADO * ZOOM, height=LADO * ZOOM,
                                  highlightthickness=0, cursor="crosshair")
        self.tela.grid(row=0, column=1, padx=(5, 15), pady=15)
        self.item = self.tela.create_image(0, 0, anchor="nw")
        self.tela.bind("<ButtonPress-1>", self.apertou)
        self.tela.bind("<B1-Motion>", self.arrastou)
        self.tela.bind("<ButtonRelease-1>", self.soltou)
        self.atualizar_tela()

    def prender_foco(self):
        try:
            self.grab_set()
            self.focus_force()
        except Exception:
            pass

    # ---------- ferramentas e cores ----------
    def escolher_ferramenta(self, chave):
        self.ferramenta = chave
        for nome, botao in self.botoes_ferramenta.items():
            botao.configure(fg_color=("#1f6aa5" if nome == chave else "gray40"))

    def escolher_cor(self):
        escolhida = colorchooser.askcolor(color=self.hex(self.cor), parent=self, title="Escolher cor")
        if escolhida and escolhida[0]:
            self.definir_cor(tuple(int(c) for c in escolhida[0]))

    def definir_cor(self, cor):
        self.cor = cor
        claro = sum(cor) > 380
        self.amostra.configure(fg_color=self.hex(cor), hover_color=self.hex(cor),
                               text_color="black" if claro else "white")
        if self.ferramenta in ("borracha", "conta_gotas"):
            self.escolher_ferramenta("lapis")

    def registrar_cor(self, cor):
        # A cor mais recente vai para o início da lista de cores usadas
        if cor in self.cores_usadas:
            self.cores_usadas.remove(cor)
        self.cores_usadas.insert(0, cor)
        del self.cores_usadas[MAX_CORES_USADAS:]
        self.definir_cor(cor)

        for filho in self.grade_cores.winfo_children():
            filho.destroy()
        for i, c in enumerate(self.cores_usadas):
            ctk.CTkButton(self.grade_cores, text="", width=26, height=26, corner_radius=4,
                          fg_color=self.hex(c), hover_color=self.hex(c), border_width=1,
                          border_color="gray50", command=lambda c=c: self.definir_cor(c)
                          ).grid(row=i // 5, column=i % 5, padx=2, pady=2)

    @staticmethod
    def hex(cor):
        return "#%02x%02x%02x" % cor

    # ---------- desenho ----------
    def ponto(self, evento):
        x = min(max(evento.x // ZOOM, 0), LADO - 1)
        y = min(max(evento.y // ZOOM, 0), LADO - 1)
        return x, y

    def cor_da_ferramenta(self):
        return BRANCO if self.ferramenta == "borracha" else self.cor

    def apertou(self, evento):
        x, y = self.ponto(evento)

        if self.ferramenta == "conta_gotas":
            self.registrar_cor(self.imagem.getpixel((x, y)))
            self.escolher_ferramenta("lapis")
            return

        self.guardar_historico()
        if self.ferramenta == "balde":
            # thresh=0: só preenche pixels com exatamente a cor clicada
            ImageDraw.floodfill(self.imagem, (x, y), self.cor, thresh=0)
            self.registrar_cor(self.cor)
        else:
            if self.ferramenta == "lapis":
                self.registrar_cor(self.cor)
            self.ultimo = (x, y)
            self.traco((x, y), (x, y))
        self.atualizar_tela()

    def arrastou(self, evento):
        if self.ferramenta in ("lapis", "borracha") and self.ultimo:
            atual = self.ponto(evento)
            self.traco(self.ultimo, atual)
            self.ultimo = atual
            self.atualizar_tela()

    def soltou(self, _evento):
        self.ultimo = None

    def traco(self, a, b):
        cor = self.cor_da_ferramenta()
        raio = int(self.tamanho.get()) / 2
        self.pincel.line([a, b], fill=cor, width=int(self.tamanho.get()))
        for x, y in (a, b):  # pontas redondas
            self.pincel.ellipse([x - raio, y - raio, x + raio, y + raio], fill=cor)

    def limpar(self):
        self.guardar_historico()
        self.pincel.rectangle([0, 0, LADO, LADO], fill=BRANCO)
        self.atualizar_tela()

    def guardar_historico(self):
        self.historico.append(self.imagem.copy())
        del self.historico[:-MAX_DESFAZER]

    def desfazer(self):
        if self.historico:
            self.imagem.paste(self.historico.pop())
            self.atualizar_tela()

    def atualizar_tela(self):
        ampliada = self.imagem.resize((LADO * ZOOM, LADO * ZOOM), Image.Resampling.NEAREST)
        self.foto = ImageTk.PhotoImage(ampliada)
        self.tela.itemconfigure(self.item, image=self.foto)

    def concluir(self):
        desenho = self.imagem.copy()
        self.destroy()
        self.ao_concluir(desenho)