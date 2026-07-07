import spade
import json
from spade.agent import Agent
from spade.behaviour import CyclicBehaviour
from spade.message import Message
from spade.template import Template

# ---- CÓDIGOS DO MAPA ----
VAZIO         = "V"
PASSEIO       = "P"
ESTRADA_H_B   = "→"
ESTRADA_H_C   = "←"
ESTRADA_V_D   = "↑"
ESTRADA_V_E   = "↓"
CRUZAMENTO_3C = "╩"
CRUZAMENTO_3B = "╦"
CRUZAMENTO_3D = "╠"
CRUZAMENTO_3E = "╣"
CRUZAMENTO_4  = "╬"
SEMAFORO      = "S"
PASSADEIRA_H  = "="
PASSADEIRA_V  = ":"
SINAL_PEOES   = "!"
PARAGEM_1     = "1"
PARAGEM_2     = "2"
V_VIRAR_DC    = "↱"
V_VIRAR_DB    = "↳"
V_VIRAR_EC    = "↰"
V_VIRAR_EB    = "↲"
V_VIRAR_CE    = "⬑"
V_VIRAR_CD    = "⬏"
V_VIRAR_BE    = "⬐"
V_VIRAR_BD    = "⬎"
MONUMENTO     = "M"
ESCOLA        = "E"
CENTRO_COM    = "Q"
LAR_IDOSOS    = "L"
FARMACIA      = "F"
HOSPITAL      = "H"
RESTAURANTE   = "R"
PARQUE        = "K"
HOTEL         = "T"
ENT_CARRO     = "N"
MUSEU         = "U"
CARREGAMENTO  = "C"

# ---- Legenda que vou enviar para o Agente principal ----
LEGENDA = {
    "V": "Vazio",
    "P": "Passeio",
    "→": "Estrada horizontal para a direita",
    "←": "Estrada horizontal para a esquerda",
    "↑": "Estrada vertical para cima",
    "↓": "Estrada vertical para baixo",
    "╬": "Cruzamento que liga 4 estradas",
    "╩": "Cruzamento que liga 3 estradas",
    "╦": "Cruzamento que liga 3 estradas",
    "╠": "Cruzamento que liga 3 estradas",
    "╣": "Cruzamento que liga 3 estradas",
    "S": "Semáforo",
    "=": "Passadeira horizontal",
    ":": "Passadeira vertical",
    "!": "Sinal de peões",
    "1": "Paragem do autocarro 1",
    "2": "Paragem do autocarro 2",
    "↱": "Viragem à direita",
    "↳": "Viragem à direita",
    "↰": "Viragem à esquerda",
    "↲": "Viragem à esquerda",
    "⬑": "Viragem para cima",
    "⬏": "Viragem para cima",
    "⬐": "Viragem para baixo",
    "⬎": "Viragem para baixo",
    "M": "Monumento",
    "E": "Escola",
    "Q": "Centro comercial",
    "L": "Lar de idosos",
    "F": "Farmácia",
    "H": "Hospital",
    "R": "Restaurante",
    "U": "Museu",
    "T": "Hotel",
    "N": "Entrada de carros nas estações de carregamento e parques de estacionamento",
    "K": "Parque de estacionamento",
    "C": "Carregamento",
}

PONTOS_INTERESSE = {
    MONUMENTO,
    MUSEU,
    HOTEL,
    ESCOLA,
    CENTRO_COM,
    LAR_IDOSOS,
    FARMACIA,
    HOSPITAL,
    RESTAURANTE,
    PARQUE,
    CARREGAMENTO,
}

# ---- So posso ter isto no mapa ---- 
SIMBOLOS_VALIDOS = {
    VAZIO,
    PASSEIO,
    ESTRADA_H_B,
    ESTRADA_H_C,
    ESTRADA_V_D,
    ESTRADA_V_E,
    CRUZAMENTO_3B,
    CRUZAMENTO_3C,
    CRUZAMENTO_3D,
    CRUZAMENTO_3E,
    CRUZAMENTO_4,
    SEMAFORO,
    PASSADEIRA_H,
    PASSADEIRA_V,
    SINAL_PEOES,
    PARAGEM_1,
    PARAGEM_2,
    V_VIRAR_DC,
    V_VIRAR_DB,
    V_VIRAR_EC,
    V_VIRAR_EB,
    V_VIRAR_CE,
    V_VIRAR_CD,
    V_VIRAR_BE,
    V_VIRAR_BD,
    MONUMENTO,
    ESCOLA,
    CENTRO_COM,
    LAR_IDOSOS,
    FARMACIA,
    HOSPITAL,
    RESTAURANTE,
    PARQUE,
    HOTEL,
    ENT_CARRO,
    MUSEU,
    CARREGAMENTO,
}

# ---- Permitir que posso ter uns por cima dos outros ----
elementos_permitidos = {
    ESTRADA_H_B,
    ESTRADA_H_C,
    ESTRADA_V_D,
    ESTRADA_V_E,
    CRUZAMENTO_3B,
    CRUZAMENTO_3C,
    CRUZAMENTO_3D,
    CRUZAMENTO_3E,
    CRUZAMENTO_4,
    V_VIRAR_DC,
    V_VIRAR_BD,
    V_VIRAR_BE,
    V_VIRAR_CD,
    V_VIRAR_CE,
    V_VIRAR_DB,
    V_VIRAR_EB,
    V_VIRAR_EC,
    PARAGEM_1,
    PARAGEM_2,
    SEMAFORO,
    PASSADEIRA_H,
    PASSADEIRA_V,
    SINAL_PEOES,
}

MATRIZ_MANUAL = [
  ['P', 'P', 'P', 'P', 'P', '!', 'P', 'P', 'P', 'P', 'P', '!', 'P', 'P', 'P', 'P', 'P', 'P', 'P', '!', 'P', 'P', 'P', 'P', 'P', '1', 'P', '!', 'P', 'P', 'P', 'P'],
  ['P', '⬐', '←', '←', '←', ':', '←', '←', '←', '←', '←', ':', '←', '←', '←', '╦', '╦', 'S', '←', ':', '←', '←', '╦', '╦', 'S', '←', '←', ':', '←', '←', '↰', 'P'],
  ['P', '↓', '↱', '→', '→', ':', '→', '→', '→', '→', '→', ':', '→', '→', 'S', '╦', '╦', '→', '→', ':', '→', 'S', '╦', '╦', '→', '→', '→', ':', '→', '⬎', '↑', '1'],
  ['P', '↓', '↑', '1', 'P', '!', 'P', 'P', 'N', 'P', 'P', '!', '1', 'P', 'P', '↓', 'S', 'P', 'P', '!', 'P', '1', '↓', 'S', 'P', 'P', 'P', '!', 'P', '↓', '↑', 'P'],
  ['P', '↓', '↑', 'P', 'M', 'M', 'V', 'K', 'K', 'K', 'V', 'V', 'Q', 'Q', '!', '=', '=', '!', 'M', 'M', 'C', 'N', '↓', '↑', 'N', 'K', 'K', 'K', 'P', '↓', '↑', 'P'],
  ['!', '=', '=', '!', 'M', 'M', 'V', 'K', 'K', 'K', 'V', 'V', 'Q', 'Q', 'P', '↓', '↑', 'P', 'M', 'M', 'C', 'N', '↓', '↑', 'N', 'K', 'K', 'K', '!', '=', '=', '!'],
  ['P', '↓', '↑', 'P', 'V', 'V', 'V', 'P', 'P', 'N', 'P', '1', '!', 'P', 'P', 'S', '↑', 'P', 'P', '!', 'P', 'P', 'S', '↑', 'P', 'V', 'V', 'C', 'N', '↓', '↑', 'P'],
  ['P', '↓', '↑', 'N', 'C', 'V', 'V', 'P', '⬐', '←', '←', '←', ':', '←', '←', '╬', '╬', 'S', '←', ':', '←', '←', '╣', '╣', 'P', 'V', 'V', 'C', 'N', '↓', '↑', 'P'],
  ['P', '↓', '↑', 'N', 'C', 'V', 'V', 'P', '↓', '↱', '→', '→', ':', '→', 'S', '╬', '╬', '→', '→', ':', '→', 'S', '╣', '╣', 'P', 'V', 'U', 'U', 'P', '↓', '↑', 'P'],
  ['P', '↓', '↑', 'N', 'C', 'V', 'V', '1', '↓', '↑', 'P', 'P', '!', 'P', 'P', '↓', 'S', 'P', 'P', '!', '1', 'P', '↓', 'S', 'P', 'V', 'U', 'U', 'P', '↓', '↑', 'P'],
  ['P', '↓', '↑', 'P', 'V', 'V', 'V', '!', '=', '=', '!', 'K', 'K', 'K', 'P', '↓', '↑', 'P', 'E', 'E', 'V', 'P', 'S', '↑', 'P', 'P', '!', 'P', 'P', 'S', '↑', 'P'],
  ['!', '=', '=', '!', 'V', 'R', 'R', 'P', '↓', '↑', 'P', 'K', 'K', 'K', '!', '=', '=', '!', 'E', 'E', 'V', 'P', '╠', '╠', 'S', '←', ':', '←', '←', '╣', '╣', 'P'],
  ['P', '↓', '↑', '1', 'V', 'R', 'R', 'P', '↓', '↑', 'P', 'K', 'K', 'K', 'P', '↓', '↑', 'P', 'V', 'C', 'C', 'P', '╠', '╠', '→', '→', ':', '→', 'S', '╣', '╣', 'P'],
  ['P', 'S', '↑', 'P', 'P', '!', 'P', 'P', 'S', '↑', 'P', '!', 'N', 'P', 'P', 'S', '↑', 'P', '!', 'N', 'N', '2', 'S', 'S', 'P', 'P', '!', '1', 'P', '↓', 'S', 'P'],
  ['P', '╠', '╠', 'S', '←', ':', '←', '←', '╬', '╬', 'S', ':', '←', '←', '←', '╬', '╬', 'S', ':', '←', '←', '←', '╣', '╣', 'P', 'R', 'R', 'V', 'P', '↓', '↑', 'P'],
  ['P', '╠', '╠', '→', '→', ':', '→', 'S', '╬', '╬', '→', ':', '→', '→', 'S', '╬', '╬', '→', ':', '→', '→', 'S', '╣', '╣', 'P', 'R', 'R', 'V', '!', '=', '=', '!'],
  ['P', '↓', 'S', 'P', 'P', '!', 'P', 'P', '↓', 'S', 'P', '!', 'P', 'P', 'P', '↓', 'S', 'P', '!', '2', 'P', 'P', '↓', 'S', 'P', 'V', 'V', 'V', 'P', '↓', '↑', 'P'],
  ['P', '↓', '↑', 'P', 'E', 'E', 'V', 'P', '↓', '↑', '2', 'L', 'L', 'V', 'P', '↓', '↑', 'P', 'H', 'H', 'H', '!', '=', '=', '!', 'K', 'K', 'K', 'N', '↓', '↑', 'P'],
  ['P', '↓', '↑', 'P', 'E', 'E', 'V', '!', '=', '=', '!', 'L', 'L', 'V', '!', '=', '=', '!', 'H', 'H', 'H', 'P', '↓', '↑', 'N', 'K', 'K', 'K', 'N', '↓', '↑', 'P'],
  ['P', '↓', '↑', 'P', 'C', 'C', 'V', 'P', '↓', '↑', 'P', 'V', 'V', 'C', 'N', '↓', '↑', 'P', 'F', 'F', 'C', 'N', '↓', '↑', '2', 'V', 'V', 'V', '!', '=', '=', '!'],
  ['P', '↓', '↑', 'P', 'N', 'N', '!', 'P', '↓', '↑', 'P', 'V', 'V', 'C', 'N', '↓', '↑', 'P', 'F', 'F', 'C', 'N', '↓', '↑', 'P', 'C', 'C', 'V', 'P', '↓', '↑', 'P'],
  ['P', '↓', '↑', 'P', '⬐', '←', ':', '←', '↲', '↑', 'P', 'R', 'R', 'C', 'N', '↓', '↑', 'P', 'V', 'V', 'V', '2', 'S', '↑', 'P', 'N', 'N', '!', 'P', 'S', '↑', 'P'],
  ['P', '↓', '↑', 'P', '↓', '↱', ':', '→', '→', '⬏', 'P', 'R', 'R', 'V', '2', '↓', '↑', 'P', 'T', 'T', 'T', 'P', '╠', '╠', 'S', '←', '←', ':', '←', '╣', '╣', 'P'],
  ['!', '=', '=', '!', '=', '=', '!', 'P', 'P', 'P', 'P', 'V', 'V', 'V', '!', '=', '=', '!', 'T', 'T', 'T', 'P', '╠', '╠', '→', '→', '→', ':', 'S', '╣', '╣', 'P'],
  ['P', 'S', '↑', 'P', 'S', '↑', '2', 'P', 'P', '!', 'P', 'P', 'P', 'P', 'P', 'S', '↑', 'P', 'P', '!', 'P', 'P', 'S', 'S', 'P', 'P', '2', '!', 'P', '↓', 'S', 'P'],
  ['P', '╠', '╠', 'S', '╩', '╩', 'S', '←', '←', ':', '←', '←', '╦', '╦', 'S', '╩', '╩', 'S', '←', ':', '←', '←', '╣', '╣', 'P', 'Q', 'Q', 'V', '!', '=', '=', '!'],
  ['P', '╠', '╠', 'S', '╩', '╩', '→', '→', '→', ':', '→', 'S', '╦', '╦', 'S', '╩', '╩', '→', '→', ':', '→', 'S', '╣', '╣', 'P', 'Q', 'Q', 'C', 'N', '↓', '↑', 'P'],
  ['P', '↓', 'S', 'P', 'P', 'P', 'P', 'P', 'P', '!', 'P', 'P', '↓', 'S', 'P', 'P', 'P', 'P', 'P', '!', 'P', 'P', '↓', 'S', 'P', 'V', 'V', 'C', 'N', '↓', '↑', 'P'],
  ['P', '↓', '↑', 'P', '2', 'P', '!', 'P', 'P', 'P', 'P', 'P', 'S', '↑', 'P', 'P', 'P', '!', 'P', 'P', 'P', 'P', 'S', '↑', 'P', 'P', '!', 'P', '2', '↓', '↑', 'P'],
  ['P', '↓', '⬑', '←', '←', '←', ':', '←', '←', '←', '←', '←', '╩', '╩', 'S', '←', '←', ':', '←', '←', '←', '←', '╩', '╩', 'S', '←', ':', '←', '←', '↲', '↑', 'P'],
  ['P', '↳', '→', '→', '→', '→', ':', '→', '→', '→', '→', 'S', '╩', '╩', '→', '→', '→', ':', '→', '→', '→', 'S', '╩', '╩', '→', '→', ':', '→', '→', '→', '⬏', 'P'],
  ['P', 'P', 'P', 'P', 'P', 'P', '!', 'P', 'P', 'P', 'P', 'P', 'P', 'P', 'P', 'P', 'P', '!', 'P', 'P', 'P', 'P', 'P', 'P', 'P', 'P', '!', 'P', 'P', 'P', 'P', 'P'],
]

# ===== CLASSE MAPA ===== 
class Mapa:
    # -----------------------------------------------------------------------------------------------------
    def __init__(self, matriz):
        self.grelha = matriz
        self.linhas = len(matriz)
        self.colunas = len(matriz[0])
        self.rota_1 = []
        self.rota_2 = []
        self.paragens_1 = []
        self.paragens_2 = []
        self.adjacencias_semaforos = []
        self.estacoes = []
        
    # -----------------------------------------------------------------------------------------------------
    def validar_matriz(self):
        erros = []

        for i, linha in enumerate(self.grelha):
            if len(linha) != self.colunas:
                erros.append(
                    f"Linha {i} tem {len(linha)} colunas; esperado: {self.colunas}"
                )

            for j, celula in enumerate(linha):
                if celula not in SIMBOLOS_VALIDOS:
                    erros.append(f"Símbolo inválido em ({i}, {j}): {celula}")

        if erros:
            print("\nERROS NA MATRIZ:")
            for erro in erros:
                print(" -", erro)
        else:
            print("\nMatriz validada com sucesso.")

    # -----------------------------------------------------------------------------------------------------        
    def validar_rota(self, nome_rota, rota):
        erros = []

        for i in range(len(rota) - 1):
            l1, c1 = rota[i]
            l2, c2 = rota[i + 1]

            distancia = abs(l1 - l2) + abs(c1 - c2)

            if distancia != 1:
                erros.append(
                    f"{nome_rota}: movimento inválido de ({l1}, {c1}) para ({l2}, {c2})"
                )

        for linha, coluna in rota:
            if not (0 <= linha < self.linhas and 0 <= coluna < self.colunas):
                erros.append(f"{nome_rota}: posição fora da matriz: ({linha}, {coluna})")
                continue

            celula = self.grelha[linha][coluna]
            if celula not in elementos_permitidos:
                erros.append(
                    f"{nome_rota}: posição inválida ({linha}, {coluna}) contém '{celula}'"
                )

        if erros:
            print(f"\nERROS NA {nome_rota}:")
            for erro in erros:
                print(" -", erro)
        else:
            print(f"\n{nome_rota} validada com sucesso.")

    # -----------------------------------------------------------------------------------------------------
    #def mostrar(self):
    #    print("\nMAPA COMPLETO:\n")
    #    header = "    " + " ".join(f"{c:2}" for c in range(self.colunas))
    #    print(header)
    #    print("   " + "-" * (3 * self.colunas))

    #    for i, linha in enumerate(self.grelha):
    #        linha_formatada = " ".join(f"{cell:2}" for cell in linha)
    #        print(f"{i:2} | {linha_formatada}")
            
    #    print()

    # -----------------------------------------------------------------------------------------------------
    def adicionar_rota_1(self, posicoes):
        self.rota_1 = posicoes

    # -----------------------------------------------------------------------------------------------------
    def adicionar_rota_2(self, posicoes):
        self.rota_2 = posicoes

    # -----------------------------------------------------------------------------------------------------
    def adicionar_paragens_1(self, paragens):
        self.paragens_1 = paragens

    # -----------------------------------------------------------------------------------------------------
    def adicionar_paragens_2(self, paragens):
        self.paragens_2 = paragens

    # -----------------------------------------------------------------------------------------------------
    #def mostrar_rotas(self):
    #    print("\nROTA AUTOCARRO 1:")
    #    print(self.rota_1)
    #    print("\nROTA AUTOCARRO 2:")
    #    print(self.rota_2)

    # -----------------------------------------------------------------------------------------------------
    #def mostrar_paragens(self):
    #    print("\nPARAGENS AUTOCARRO 1:")
    #    print(self.paragens_1)
    #    print("\nPARAGENS AUTOCARRO 2:")
    #    print(self.paragens_2)

    # -----------------------------------------------------------------------------------------------------
    def adjacencia_semaforos(self):
        self.adjacencias_semaforos = [
            {"verde": [(1, 17), (2, 14)],"vermelho": [(3, 16)]},
            {"verde": [(2, 21), (1, 24)],"vermelho": [(3, 23)]},
            {"verde": [(6, 15), (9, 16)],"vermelho": [(8, 14), (7, 17)]},
            {"verde": [(6, 22), (9, 23)],"vermelho": [(8, 21)]},
            {"verde": [(10, 22), (13, 23)],"vermelho": [(11, 24)]},
            {"verde": [(10, 29), (13, 30)],"vermelho": [(12, 28)]},
            {"verde": [(13, 1), (16, 2)],"vermelho": [(14, 3)]},
            {"verde": [(13, 8), (16, 9)],"vermelho": [(15, 7), (14, 10)]},
            {"verde": [(13, 15), (16, 16)],"vermelho": [(15, 14), (14, 17)]},
            {"verde": [(13, 22), (16, 23)],"vermelho": [(15, 21)]},
            {"verde": [(26, 3), (25, 6)],"vermelho": [(24, 4)]},
            {"verde": [(26, 11), (25, 14)],"vermelho": [(27, 13)]},
            {"verde": [(26, 14), (25, 17)],"vermelho": [(24, 15)]},
            {"verde": [(24, 22), (27, 23)],"vermelho": [(26, 21)]},
            {"verde": [(21, 22), (24, 23)],"vermelho": [(22, 24)]},
            {"verde": [(21, 29), (24, 30)],"vermelho": [(23, 28)]},
            {"verde": [(30, 11), (29, 14)],"vermelho": [(28, 12)]},
            {"verde": [(30, 21), (29, 24)],"vermelho": [(28, 22)]},
        ]
    
    # -----------------------------------------------------------------------------------------------------
    def coord_estacoes(self):
        self.estacoes = [(4, 20), (5, 20), (6, 25), (7, 25), (7, 4), (8, 4), (9, 4), (12, 19), (12, 20), (19, 4), (19, 5), (19, 13), (20, 13), (21, 13), (19, 20), (20, 20), (20, 25), (20, 26), (20, 27), (27, 25)]

# ===== FUNÇÃO QUE CRIA O MAPA =====
def criar_mapa_personalizado():
    mapa = Mapa(MATRIZ_MANUAL)

    rota_1 = [
        (3, 2), (2, 2), 
        (2, 3), (2, 4), (2, 5), (2, 6), (2, 7), (2, 8), (2, 9), (2, 10), (2, 11), (2, 12), (2, 13), (2, 14), (2, 15), 
        (3, 15), (4, 15), (5, 15), (6, 15), (7, 15), (8, 15), 
        (8, 16), (8, 17), (8, 18), (8, 19), (8, 20), (8, 21), (8, 22), 
        (9, 22), (10, 22), (11, 22), (12, 22), 
        (12, 23), (12, 24), (12, 25), (12, 26), (12, 27), (12, 28), (12, 29), (12, 30), 
        (11, 30), (10, 30), (9, 30), (8, 30), (7, 30), (6, 30), (5, 30), (4, 30), (3, 30), (2, 30), (1, 30), 
        (1, 29), (1, 28), (1, 27), (1, 26), (1, 25), (1, 24), (1, 23), (1, 22),   
        (2, 22), (3, 22), (4, 22), (5, 22), (6, 22), (7, 22), 
        (7, 21), (7, 20), (7, 19), (7, 18), (7, 17), (7, 16), (7, 15), (7, 14), (7, 13), (7, 12), (7, 11), (7, 10), (7, 9), (7, 8), 
        (8, 8), (9, 8), (10, 8), (11, 8), (12, 8), (13, 8), (14, 8), 
        (14, 7), (14, 6), (14, 5), (14, 4), (14, 3), (14, 2), 
        (13, 2), (12, 2), (11, 2), (10, 2), (9, 2), (8, 2), (7, 2), (6, 2), (5, 2), (4, 2), (3, 2), 
    ]

    paragens_1 = [(3, 3), (3, 12), (9, 20), (13, 27), (2, 31), (0, 25), (3, 21), (6, 11), (9, 7), (12, 3)]

    rota_2 = [
        (28, 29), (29, 29), 
        (29, 28), (29, 27), (29, 26), (29, 25), (29, 24), (29, 23), 
        (28, 23), (27, 23), (26, 23), (25, 23), (24, 23), (23, 23), (22, 23), (21, 23), (20, 23), (19, 23), (18, 23), (17, 23), (16, 23), (15, 23), (14, 23), 
        (14, 22), (14, 21), (14, 20), (14, 19), (14, 18), (14, 17), (14, 16), (14, 15), 
        (15, 15), (16, 15), (17, 15), (18, 15), (19, 15), (20, 15), (21, 15), (22, 15), (23, 15), (24, 15), (25, 15), 
        (25, 14), (25, 13), (25, 12), 
        (26, 12), (27, 12), (28, 12), (29, 12), 
        (29, 11), (29, 10), (29, 9), (29, 8), (29, 7), (29, 6), (29, 5), (29, 4), (29, 3), (29, 2), 
        (28, 2), (27, 2), (26, 2), 
        (26, 3), (26, 4), (26, 5), 
        (25, 5), (24, 5), (23, 5), (22, 5), 
        (22, 6), (22, 7), (22, 8), (22, 9), 
        (21, 9), (20, 9), (19, 9), (18, 9), (17, 9), (16, 9), (15, 9), 
        (15, 10), (15, 11), (15, 12), (15, 13), (15, 14), (15, 15), (15, 16), (15, 17), (15, 18), (15, 19), (15, 20), (15, 21), (15, 22), 
        (16, 22), (17, 22), (18, 22), (19, 22), (20, 22), (21, 22), (22, 22), (23, 22), 
        (23, 23), (23, 24), (23, 25), (23, 26), (23, 27), (23, 28), (23, 29), 
        (24, 29), (25, 29), (26, 29), (27, 29), (28, 29), 
    ]

    paragens_2 = [(28, 28), (19, 24), (13, 21), (22, 14), (28, 4), (24, 6), (17, 10), (16, 19), (21, 21), (24, 26)]

    mapa.adicionar_rota_1(rota_1)
    mapa.adicionar_paragens_1(paragens_1)
    mapa.adicionar_rota_2(rota_2)
    mapa.adicionar_paragens_2(paragens_2)
    mapa.adjacencia_semaforos()
    mapa.coord_estacoes()

    return mapa

# ===== Agente que responde a pedidos de mapa =====
class AgenteMapa(Agent):

# -----------------------------------------------------------------------------------------------------
    class ResponderPedidoMapa(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=10)

            if not msg:
                return

            conversation_id = msg.get_metadata("conversation-id")
            remetente = str(msg.sender)

            mapa = criar_mapa_personalizado()
            #mapa.validar_matriz()
            #mapa.validar_rota("ROTA 1", mapa.rota_1)
            #mapa.validar_rota("ROTA 2", mapa.rota_2)
            
            dados_mapa = {
                "matriz": mapa.grelha,
                "legenda": LEGENDA,
            }

            resposta = Message(to=remetente)
            resposta.set_metadata("performative", "inform")
            resposta.set_metadata("ontology", "resposta_mapa")

            if conversation_id:
                resposta.set_metadata("conversation-id", conversation_id)

            resposta.body = json.dumps(dados_mapa, ensure_ascii=False)

            await self.send(resposta)
            print(f"[AgenteMapa]: Mapa enviado para {remetente}.")
    
# -----------------------------------------------------------------------------------------------------
    class ResponderPedidoSemaforos(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=10)

            if not msg:
                return

            conversation_id = msg.get_metadata("conversation-id")
            remetente = str(msg.sender)

            mapa = criar_mapa_personalizado()

            dados_mapa = {
                "adjacencias_semaforos": mapa.adjacencias_semaforos,
            }

            resposta = Message(to=remetente)
            resposta.set_metadata("performative", "inform")
            resposta.set_metadata("ontology", "resposta_semaforos")

            if conversation_id:
                resposta.set_metadata("conversation-id", conversation_id)

            resposta.body = json.dumps(dados_mapa, ensure_ascii=False)

            await self.send(resposta)
            print(f"[AgenteMapa]: Semaforos enviados para {remetente}.")

# -----------------------------------------------------------------------------------------------------
    class ResponderPedidoCoord(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=10)

            if not msg:
                return

            conversation_id = msg.get_metadata("conversation-id")
            remetente = str(msg.sender)

            mapa = criar_mapa_personalizado()

            corpo = json.loads(msg.body)
            tipo = corpo.get("tipo")

            if tipo == "estacoes":
                dados_mapa = {"estacoes": mapa.estacoes}

            elif tipo == "rotas_paragens":
                dados_mapa = {"rota_1": mapa.rota_1, "rota_2": mapa.rota_2, "paragens_1": mapa.paragens_1, "paragens_2": mapa.paragens_2}

            else:
                dados_mapa = {"erro": "tipo de coordenadas desconhecido"}

            resposta = Message(to=remetente)
            resposta.set_metadata("performative", "inform")
            resposta.set_metadata("ontology", "resposta_coord")

            if conversation_id:
                resposta.set_metadata("conversation-id", conversation_id)

            resposta.body = json.dumps(dados_mapa, ensure_ascii=False)

            await self.send(resposta)
            print(f"[AgenteMapa]: resposta_coord enviada para {remetente}. Tipo: {tipo}")

# -----------------------------------------------------------------------------------------------------
    async def setup(self):
        print(f"[AgenteMapa]: Iniciado...")

        template_mapa = Template()
        template_mapa.set_metadata("ontology", "pedido_mapa")

        template_semaforos = Template()
        template_semaforos.set_metadata("ontology", "pedido_semaforos")

        template_coord = Template()
        template_coord.set_metadata("ontology", "pedido_coord")

        self.add_behaviour(self.ResponderPedidoMapa(),template_mapa)
        self.add_behaviour(self.ResponderPedidoSemaforos(),template_semaforos)
        self.add_behaviour(self.ResponderPedidoCoord(),template_coord)

MapMatrixAgent = AgenteMapa
