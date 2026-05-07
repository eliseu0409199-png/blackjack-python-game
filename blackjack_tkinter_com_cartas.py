import tkinter as tk
from tkinter import messagebox, Label
import random
from pathlib import Path
import pygame
pygame.mixer.init()


try:
    from PIL import Image, ImageTk
except ImportError:
    raise SystemExit("Erro: instale o Pillow com o comando: pip install pillow")


# =========================
# CONFIGURAÇÃO DA IMAGEM DAS CARTAS
# =========================

# A imagem precisa estar na mesma pasta deste arquivo .py
IMAGEM_SPRITE = "cartas.png"

LARGURA_CARTA = 112
ALTURA_CARTA = 170

# Coordenadas da sprite sheet
COLUNAS_X = [35, 154, 272, 392, 510, 629, 748, 867, 986, 1105, 1225, 1347, 1471]
LINHAS_Y = [24, 204, 387, 568]

# Coordenadas da carta virada
VERSO_X = 844
VERSO_Y = 755
VERSO_LARGURA = 112
VERSO_ALTURA = 174

TAMANHO_CARTA_TELA = (80, 120)


# =========================
# DADOS DO JOGO
# =========================

naipes = ("Copas", "Ouros", "Paus", "Espadas")

cartas = (
    "Ás",
    "Dois",
    "Três",
    "Quatro",
    "Cinco",
    "Seis",
    "Sete",
    "Oito",
    "Nove",
    "Dez",
    "Valete",
    "Dama",
    "Rei",
)

valores = {
    "Ás": 11,
    "Dois": 2,
    "Três": 3,
    "Quatro": 4,
    "Cinco": 5,
    "Seis": 6,
    "Sete": 7,
    "Oito": 8,
    "Nove": 9,
    "Dez": 10,
    "Valete": 10,
    "Dama": 10,
    "Rei": 10,
}

mapa_cartas = {
    "Ás": 0,
    "Dois": 1,
    "Três": 2,
    "Quatro": 3,
    "Cinco": 4,
    "Seis": 5,
    "Sete": 6,
    "Oito": 7,
    "Nove": 8,
    "Dez": 9,
    "Valete": 10,
    "Dama": 11,
    "Rei": 12,
}

mapa_naipes = {
    "Copas": 0,
    "Ouros": 1,
    "Paus": 2,
    "Espadas": 3,
}


class Carta:
    def __init__(self, naipe, carta):
        self.naipe = naipe
        self.carta = carta
        self.valor = valores[carta]

    def __str__(self):
        return f"{self.carta} de {self.naipe}"


class Baralho:
    def __init__(self):
        self.todas_as_cartas = []
        for naipe in naipes:
            for carta in cartas:
                self.todas_as_cartas.append(Carta(naipe, carta))

    def embaralhar(self):
        random.shuffle(self.todas_as_cartas)

    def distribuir_uma(self):
        return self.todas_as_cartas.pop()


class BlackjackApp:
    label_fundo: Label

    def __init__(self, janela):
        self.fundo_tk = None
        self.label_dealer_titulo = None
        self.label_fichas = None
        self.janela = janela
        self.janela.title("BlackJack em Python")
        self.janela.geometry("1000x700")
        self.janela.configure(bg="#0b5f35")
        self.janela.resizable(False, False)

        self.fichas = 100
        self.aposta = 0
        self.numero_rodada = 0

        self.baralho = None
        self.cartas_jogador = []
        self.cartas_dealer = []
        self.dealer_revelado = False
        self.rodada_ativa = False

        self.imagens_cache = []
        self.labels_cartas = []

        self.carregar_sprite()
        self.carregar_musica()
        self.carregar_fundo()
        self.criar_interface()
        self.atualizar_tela()

    def carregar_musica(self):

        caminho_musica = Path(__file__).parent / "vegas.mp3"

        pygame.mixer.music.load(caminho_musica)

        pygame.mixer.music.set_volume(0.1)

        pygame.mixer.music.play(-1)

    def carregar_fundo(self):
        caminho_fundo = Path(__file__).parent / "mesa.png"

        if not caminho_fundo.exists():
            messagebox.showerror(
                "Imagem de fundo não encontrada",
                "Coloque a imagem 'mesa.png' na mesma pasta do arquivo Python."
            )
            return

        imagem_fundo = Image.open(caminho_fundo)
        imagem_fundo = imagem_fundo.resize((1000, 700))

        self.fundo_tk = ImageTk.PhotoImage(imagem_fundo)

        self.label_fundo = tk.Label(self.janela, image=self.fundo_tk)
        self.label_fundo.place(x=0, y=0, relwidth=1, relheight=1)

    def carregar_sprite(self):
        caminho = Path(__file__).parent / IMAGEM_SPRITE

        if not caminho.exists():
            messagebox.showerror(
                "Imagem não encontrada",
                f"Coloque a imagem '{IMAGEM_SPRITE}' na mesma pasta deste arquivo Python."
            )
            raise FileNotFoundError(f"Imagem não encontrada: {caminho}")

        self.sprite = Image.open(caminho)

    def pegar_carta_imagem(self, coluna, linha):
        x1 = COLUNAS_X[coluna]
        y1 = LINHAS_Y[linha]
        x2 = x1 + LARGURA_CARTA
        y2 = y1 + ALTURA_CARTA

        carta = self.sprite.crop((x1, y1, x2, y2))
        carta = carta.resize(TAMANHO_CARTA_TELA)

        foto = ImageTk.PhotoImage(carta)
        self.imagens_cache.append(foto)
        return foto

    def pegar_verso_imagem(self):
        x1 = VERSO_X
        y1 = VERSO_Y
        x2 = x1 + VERSO_LARGURA
        y2 = y1 + VERSO_ALTURA

        carta = self.sprite.crop((x1, y1, x2, y2))
        carta = carta.resize(TAMANHO_CARTA_TELA)

        foto = ImageTk.PhotoImage(carta)
        self.imagens_cache.append(foto)
        return foto

    def imagem_da_carta(self, carta):
        coluna = mapa_cartas[carta.carta]
        linha = mapa_naipes[carta.naipe]
        return self.pegar_carta_imagem(coluna, linha)

    def criar_interface(self):
        titulo = tk.Label(
            self.janela,
            text="BLACKJACK",
            font=("Arial", 28, "bold"),
            fg="white",
            bg="#0b5f35",
        )
        titulo.place(x=380, y=15)

        self.label_fichas = tk.Label(
            self.janela,
            text="Fichas: 100",
            font=("Arial", 16, "bold"),
            fg="white",
            bg="black",
        )
        self.label_fichas.place(x=30, y=20)

        self.label_rodada = tk.Label(
            self.janela,
            text="Rodada: 0",
            font=("Arial", 14, "bold"),
            fg="white",
            bg="black",
        )
        self.label_rodada.place(x=30, y=55)

        tk.Label(
            self.janela,
            text="Aposta:",
            font=("Arial", 13, "bold"),
            fg="white",
            bg="#0b5f35",
        ).place(x=780, y=25)

        self.entry_aposta = tk.Entry(self.janela, font=("Arial", 13), width=8, justify="center")
        self.entry_aposta.place(x=850, y=25)

        self.botao_iniciar = tk.Button(
            self.janela,
            text="Iniciar rodada",
            font=("Arial", 12, "bold"),
            width=16,
            command=self.iniciar_rodada,
        )
        self.botao_iniciar.place(x=780, y=60)

        self.label_dealer_titulo = tk.Label(
            self.janela,
            text="Dealer",
            font=("Arial", 18, "bold"),
            fg="white",
            bg="black",
        )
        self.label_dealer_titulo.place(relx=0.5, y=95, anchor="center")

        self.label_dealer_total = tk.Label(
            self.janela,
            text="Total visível: 0",
            font=("Arial", 13, "bold"),
            fg="white",
            bg="black",
        )
        self.label_dealer_total.place(relx=0.5, y=125, anchor="center")

        self.label_jogador_titulo = tk.Label(
            self.janela,
            text="Você",
            font=("Arial", 18, "bold"),
            fg="white",
            bg="black",
        )
        self.label_jogador_titulo.place(relx=0.5, y=390, anchor="center")

        self.label_jogador_total = tk.Label(
            self.janela,
            text="Total: 0",
            font=("Arial", 13, "bold"),
            fg="white",
            bg="black",
        )
        self.label_jogador_total.place(relx=0.5, y=420, anchor="center")

        self.label_resultado = tk.Label(
            self.janela,
            text="Digite sua aposta e clique em Iniciar rodada.",
            font=("Arial", 15, "bold"),
            fg="yellow",
            bg="#0b5f35",
            wraplength=850,
            justify="center",
            anchor="center",
        )
        self.label_resultado.place(x=100, y=330, width=800)

        self.botao_comprar = tk.Button(
            self.janela,
            text="Comprar carta",
            font=("Arial", 13, "bold"),
            width=16,
            command=self.comprar_carta,
            state="disabled",
        )
        self.botao_comprar.place(x=310, y=625)

        self.botao_parar = tk.Button(
            self.janela,
            text="Parar",
            font=("Arial", 13, "bold"),
            width=16,
            command=self.parar,
            state="disabled",
        )
        self.botao_parar.place(x=510, y=625)

        self.label_creditos = tk.Label(
            self.janela,
            text="Desenvolvido por: Eliseu Varjão",
            font=("Arial", 14, "bold"),
            fg="yellow",
            bg="black",
        )

        self.label_creditos.place(x=20, y=660)

        self.label_creditos.place(relx=0.5, y=680, anchor="center")


    def limpar_cartas_visuais(self):
        for label in self.labels_cartas:
            label.destroy()

        self.labels_cartas.clear()
        self.imagens_cache.clear()

    def calcular_total(self, mao):
        total = sum(carta.valor for carta in mao)

        # Ajuste automático do Ás:
        # se passar de 21, o Ás muda de 11 para 1.
        for carta in mao:
            if total > 21 and carta.carta == "Ás" and carta.valor == 11:
                carta.valor = 1
                total -= 10

        return total

    def total_visivel_dealer(self):
        if not self.cartas_dealer:
            return 0

        if self.dealer_revelado:
            return self.calcular_total(self.cartas_dealer)

        return self.cartas_dealer[0].valor

    def atualizar_tela(self):
        self.limpar_cartas_visuais()

        self.label_fichas.config(text=f"Fichas: {self.fichas}")
        self.label_rodada.config(text=f"Rodada: {self.numero_rodada}")

        total_jogador = self.calcular_total(self.cartas_jogador) if self.cartas_jogador else 0
        total_dealer = self.total_visivel_dealer()

        self.label_jogador_total.config(text=f"Total: {total_jogador}")

        if self.dealer_revelado:
            self.label_dealer_total.config(text=f"Total: {total_dealer}")
        else:
            self.label_dealer_total.config(text=f"Total visível: {total_dealer}")

        # Cartas do dealer
        inicio_x_dealer = 360
        y_dealer = 165

        for i, carta in enumerate(self.cartas_dealer):
            if i == 1 and not self.dealer_revelado:
                foto = self.pegar_verso_imagem()
            else:
                foto = self.imagem_da_carta(carta)

            label = tk.Label(self.janela, image=foto, bg="#0b5f35", bd=0)
            label.image = foto
            label.place(x=inicio_x_dealer + i * 90, y=y_dealer)
            self.labels_cartas.append(label)

        # Cartas do jogador
        inicio_x_jogador = 300
        y_jogador = 455

        for i, carta in enumerate(self.cartas_jogador):
            foto = self.imagem_da_carta(carta)

            label = tk.Label(self.janela, image=foto, bg="#0b5f35", bd=0)
            label.image = foto
            label.place(x=inicio_x_jogador + i * 90, y=y_jogador)
            self.labels_cartas.append(label)

    def iniciar_rodada(self):
        if self.fichas <= 0:
            messagebox.showinfo("Fim de jogo", "Você está sem fichas.")
            return

        try:
            aposta = int(self.entry_aposta.get())
        except ValueError:
            messagebox.showwarning("Aposta inválida", "Digite apenas números na aposta.")
            return

        if aposta <= 0:
            messagebox.showwarning("Aposta inválida", "A aposta precisa ser maior que zero.")
            return

        if aposta > self.fichas:
            messagebox.showwarning("Fichas insuficientes", "Você não tem fichas suficientes.")
            return

        self.aposta = aposta
        self.fichas -= aposta
        self.numero_rodada += 1

        self.baralho = Baralho()
        self.baralho.embaralhar()

        self.cartas_jogador = []
        self.cartas_dealer = []

        for _ in range(2):
            self.cartas_jogador.append(self.baralho.distribuir_uma())
            self.cartas_dealer.append(self.baralho.distribuir_uma())

        self.dealer_revelado = False
        self.rodada_ativa = True

        self.botao_comprar.config(state="normal")
        self.botao_parar.config(state="normal")
        self.botao_iniciar.config(state="disabled")
        self.entry_aposta.config(state="disabled")

        self.label_resultado.config(text="Rodada iniciada! Escolha comprar carta ou parar.")
        self.atualizar_tela()

        total_jogador = self.calcular_total(self.cartas_jogador)

        if total_jogador == 21:
            self.finalizar_rodada("blackjack")

    def comprar_carta(self):
        if not self.rodada_ativa:
            return

        self.cartas_jogador.append(self.baralho.distribuir_uma())
        total_jogador = self.calcular_total(self.cartas_jogador)

        if total_jogador > 21:
            self.dealer_revelado = True
            self.atualizar_tela()
            self.finalizar_rodada("jogador_estourou")
        elif total_jogador == 21:
            self.atualizar_tela()
            self.finalizar_rodada("blackjack")
        else:
            self.label_resultado.config(text=f"Você comprou uma carta. Seu total agora é {total_jogador}.")
            self.atualizar_tela()

    def parar(self):
        if not self.rodada_ativa:
            return

        self.dealer_revelado = True

        total_jogador = self.calcular_total(self.cartas_jogador)
        total_dealer = self.calcular_total(self.cartas_dealer)

        while total_dealer < 17:
            self.cartas_dealer.append(self.baralho.distribuir_uma())
            total_dealer = self.calcular_total(self.cartas_dealer)

        self.atualizar_tela()

        if total_dealer > 21:
            self.finalizar_rodada("dealer_estourou")
        elif total_jogador > total_dealer:
            self.finalizar_rodada("jogador_venceu")
        elif total_jogador < total_dealer:
            self.finalizar_rodada("dealer_venceu")
        else:
            self.finalizar_rodada("empate")

    def finalizar_rodada(self, resultado):
        self.rodada_ativa = False
        self.dealer_revelado = True

        total_jogador = self.calcular_total(self.cartas_jogador)
        total_dealer = self.calcular_total(self.cartas_dealer)

        if resultado == "jogador_estourou":
            mensagem = f"Você estourou com {total_jogador}. Perdeu a aposta."

        elif resultado == "dealer_estourou":
            self.fichas += self.aposta * 2
            mensagem = f"Dealer estourou com {total_dealer}. Você venceu e recebeu 2x a aposta!"

        elif resultado == "blackjack":
            self.fichas += self.aposta * 3
            mensagem = "BlackJack! Você fez 21 e recebeu 3x a aposta!"

        elif resultado == "jogador_venceu":
            self.fichas += self.aposta * 2
            mensagem = f"Você venceu! Você: {total_jogador} | Dealer: {total_dealer}. Recebeu 2x a aposta."

        elif resultado == "dealer_venceu":
            mensagem = f"Dealer venceu. Você: {total_jogador} | Dealer: {total_dealer}. Você perdeu a aposta."

        elif resultado == "empate":
            self.fichas += self.aposta
            mensagem = f"Empate! Você: {total_jogador} | Dealer: {total_dealer}. Aposta devolvida."

        else:
            mensagem = "Rodada finalizada."

        if self.fichas <= 0:
            mensagem += " Você ficou sem fichas. Fim de jogo."
            self.botao_iniciar.config(state="disabled")
        else:
            self.botao_iniciar.config(state="normal")

        self.botao_comprar.config(state="disabled")
        self.botao_parar.config(state="disabled")
        self.entry_aposta.config(state="normal")
        self.entry_aposta.delete(0, tk.END)

        self.label_resultado.config(text=mensagem)
        self.atualizar_tela()


if __name__ == "__main__":
    janela = tk.Tk()
    app = BlackjackApp(janela)
    janela.mainloop()
