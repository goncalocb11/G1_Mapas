import json
import uuid
import heapq
from collections import deque
from spade.agent import Agent
from spade.behaviour import CyclicBehaviour, OneShotBehaviour
from spade.message import Message


CELULAS_CARRO = frozenset({"→", "←", "↑", "↓", "╬", "╩", "╦", "╠", "╣", "S", "↱", "↳", "↰", "↲", "⬑", "⬏", "⬐", "⬎", "N", "=", ":"})
CELULAS_PE = frozenset({"P", "!", "=", ":", "1", "2"})
CELULAS_PARAGEM_1 = frozenset({"1"})
CELULAS_PARAGEM_2 = frozenset({"2"})

_U = (-1,  0) #(cima)
_D = ( 1,  0) #(baixo)
_R = ( 0,  1) #(direita)
_L = ( 0, -1) #(esquerda)
_ALL4 = frozenset([_U, _D, _R, _L]) #Cruzamentos e semaforos

DIRECOES_CARRO: dict = {

    # Estradas direcionais
    "→": frozenset([_R]),
    "←": frozenset([_L]),
    "↑": frozenset([_U]),
    "↓": frozenset([_D]),

    # Cruzamentos e semáforos 
    "╬": _ALL4, "╩": _ALL4, "╦": _ALL4, "╠": _ALL4, "╣": _ALL4,
    "S": _ALL4,
    "N": _ALL4,

    # Viragens
    "↱": frozenset([_U, _R]),  
    "↳": frozenset([_D, _R]), 
    "↰": frozenset([_U, _L]),  
    "↲": frozenset([_D, _L]),  
    "⬑": frozenset([_U, _L]),  
    "⬏": frozenset([_U, _R]),  
    "⬐": frozenset([_D, _L]),  
    "⬎": frozenset([_D, _R]),  

    # Passadeiras
    "=": frozenset([_U, _D]),
    ":": frozenset([_L, _R]),   
}

CELL_SIZE_M   = 10.0   # cada célula representa 10 metros
WALK_SPEED_MS =  1.4   # velocidade a pé: 5 km/h
CAR_SPEED_MS  =  8.33  # velocidade de carro: 30 km/h (urbano)
BUS_SPEED_MS  =  5.56  # velocidade de autocarro: 20 km/h (com paragens)


class AgenteRotas(Agent):

# ---------------------------------------------------------------------------------------------------------
    class PedirMatriz(OneShotBehaviour):
        async def run(self):
            conversation_id = f"pedido_matriz_{uuid.uuid4().hex[:8]}"
            self.agent.conversation_matriz = conversation_id

            pedido = Message(to=self.agent.jid_principal)
            pedido.set_metadata("performative", "request")
            pedido.set_metadata("ontology", "pedido_matriz")
            pedido.set_metadata("conversation-id", conversation_id)
            pedido.body = json.dumps({"pedido": "quero_a_matriz"}, ensure_ascii=False)

            await self.send(pedido)
            print(f"[AgenteRotas]: Pedido de matriz enviado ao AgentePrincipal.")

# ---------------------------------------------------------------------------------------------------------
    class PedirLinhasAutocarros(OneShotBehaviour):
        async def run(self):
            conversation_id = f"pedido_rotas_paragens_{uuid.uuid4().hex[:8]}"
            self.agent.conversation_rotas_paragens = conversation_id

            pedido = Message(to=self.agent.jid_principal)
            pedido.set_metadata("performative", "request")
            pedido.set_metadata("ontology", "pedido_coord")
            pedido.set_metadata("conversation-id", conversation_id)
            pedido.body = json.dumps({"tipo": "rotas_paragens"}, ensure_ascii=False)

            await self.send(pedido)
            print("[AgenteRotas]: Pedido de rotas e paragens enviado ao AgentePrincipal.")

# ---------------------------------------------------------------------------------------------------------
    class GerirMensagens(CyclicBehaviour):

        async def run(self):
            msg = await self.receive(timeout=10)

            if not msg:
                return

            ontology = msg.get_metadata("ontology")
            conv_id  = msg.get_metadata("conversation-id")

            if ontology == "resposta_matriz":
                await self.tratar_resposta_matriz(msg, conv_id)

            elif ontology == "resposta_coord":
                await self.tratar_resposta_coord(msg, conv_id)

            elif ontology == "pedido_rota":
                await self.tratar_pedido_rota(msg, conv_id)

            else:
                print(f"[AgenteRotas]: Mensagem ignorada. Ontology: {ontology}")

        # ----------------------------------------------------------------------
        async def tratar_resposta_matriz(self, msg, conv_id):
            if conv_id != self.agent.conversation_matriz:
                print("[AgenteRotas]: resposta_matriz ignorada — conversation-id não corresponde.")
                return

            dados = json.loads(msg.body)
            self.agent.matriz = dados["matriz"]
            print("[AgenteRotas]: Matriz recebida com sucesso.")

        # ----------------------------------------------------------------------
        async def tratar_resposta_coord(self, msg, conv_id):
            if conv_id != self.agent.conversation_rotas_paragens:
                print("[AgenteRotas]: resposta_coord ignorada — conversation-id não corresponde.")
                return

            dados = json.loads(msg.body)
            self.agent.rota_1     = dados.get("rota_1",     [])
            self.agent.rota_2     = dados.get("rota_2",     [])
            self.agent.paragens_1 = dados.get("paragens_1", [])
            self.agent.paragens_2 = dados.get("paragens_2", [])
            print("[AgenteRotas]: Rotas de Autocarros recebidas com sucesso.")
            print("[AgenteRotas]: Paragens de Autocarros recebidas com sucesso.")

        # ----------------------------------------------------------------------
        async def tratar_pedido_rota(self, msg, conv_id):
            dados   = json.loads(msg.body)
            inicio  = tuple(dados["inicio"])
            destino = tuple(dados["destino"])

            if not conv_id:
                conv_id = f"rota_{uuid.uuid4().hex[:8]}"

            self.agent.pedidos_rota_pendentes[conv_id] = {
                "remetente": str(msg.sender),
                "inicio":    inicio,
                "destino":   destino,
            }

            print(f"[AgenteRotas]: Pedido recebido de {str(msg.sender)}.")
            print(f"[AgenteRotas]: Início: {inicio}, Destino: {destino}. A calcular rotas...")

            await self.tentar_calcular_rota(conv_id)

        # ----------------------------------------------------------------------
        async def tentar_calcular_rota(self, rota_id):
            estado = self.agent.pedidos_rota_pendentes.get(rota_id)
            if estado is None:
                return

            if self.agent.matriz is None:
                print("[AgenteRotas]: Matriz ainda não disponível.")
                return
            if not self.agent.rota_1 and not self.agent.rota_2:
                print("[AgenteRotas]: Rotas de autocarro ainda não disponíveis.")
                return

            print(f"[AgenteRotas]: Todos os dados disponíveis. A calcular rotas para {rota_id}...")

            try:
                resultado = self.agent.calcular_todas_rotas(
                    self.agent.matriz,
                    estado["inicio"],
                    estado["destino"],
                    self.agent.rota_1,     self.agent.rota_2,
                    self.agent.paragens_1, self.agent.paragens_2,
                )
                resultado["sucesso"] = True
            except Exception as e:
                import traceback; traceback.print_exc()
                resultado = {"sucesso": False, "erro": str(e)}
                print(f"[AgenteRotas]: Erro ao calcular rota: {e}")

            resp = Message(to=self.agent.jid_principal)
            resp.set_metadata("performative",    "inform")
            resp.set_metadata("ontology",        "resposta_rota")
            resp.set_metadata("conversation-id", rota_id)
            resp.body = json.dumps(resultado, ensure_ascii=False)
            await self.send(resp)

            self.agent.pedidos_rota_pendentes.pop(rota_id, None)
            print(f"[AgenteRotas]: Resposta de rota enviada ao AgentePrincipal (ID: {rota_id}).")

    #  --- ALGORITMOS DE PATHFINDING ---

    @staticmethod
    def a_star(matriz, inicio, destino, celulas_permitidas, direcoes=None):
        
        linhas  = len(matriz)
        colunas = len(matriz[0])

        # --- Verifica se a celula pertence a matriz para nao sair fora da matriz ---
        def valido(r, c):
            return 0 <= r < linhas and 0 <= c < colunas

        # --- Usa uma distancia de manhattan pra verificar quantas celulas faltam ate ao destino ---
        def h(a, b):
            return abs(a[0]-b[0]) + abs(a[1]-b[1])

        # --- Faz verificações ---
        if not valido(*inicio) or not valido(*destino):
            return None
        if matriz[inicio[0]][inicio[1]]  not in celulas_permitidas:
            return None
        if matriz[destino[0]][destino[1]] not in celulas_permitidas:
            return None

        heap      = [(h(inicio, destino), 0, inicio)]
        veio_de   = {}
        custo_g   = {inicio: 0}
        visitados = set()
        dirs      = [_U, _D, _R, _L]

        while heap:
            _, g, atual = heapq.heappop(heap)

            if atual in visitados:
                continue

            visitados.add(atual)

            if atual == destino:
                caminho = []

                while atual in veio_de:
                    caminho.append(atual); atual = veio_de[atual]

                caminho.append(inicio)
                return list(reversed(caminho))

            for dr, dc in dirs:
                nr, nc = atual[0]+dr, atual[1]+dc
                viz = (nr, nc)

                if not valido(nr, nc) or viz in visitados:
                    continue

                if matriz[nr][nc] not in celulas_permitidas:
                    continue

                # ---- verificação de sentido (apenas para carro/autocarro) ----
                if direcoes is not None:
                    mov = (dr, dc)
                    # A célula atual tem de permitir sair nesta direcção
                    if mov not in direcoes.get(matriz[atual[0]][atual[1]], frozenset()):
                        continue

                    # A célula de destino tem de permitir trânsito nesta direcção
                    if mov not in direcoes.get(matriz[nr][nc], frozenset()):
                        continue

                # --------------------------------------------------------------
                ng = g + 1
                if viz not in custo_g or ng < custo_g[viz]:
                    custo_g[viz] = ng
                    heapq.heappush(heap, (ng + h(viz, destino), ng, viz))
                    veio_de[viz] = atual
        return None

    @staticmethod
    def bfs_candidatos(matriz, pos, tipos_alvo, n=4):
        """ Devolve até 'n' células mais próximas (por BFS) cujo símbolo está em 'tipos_alvo'. Usado para encontrar candidatos de entrada/saída
        na estrada quando o ponto está no passeio. Devolve lista de (celula, distancia_em_células). """

        linhas  = len(matriz)
        colunas = len(matriz[0])
        r0, c0  = pos
        if not (0 <= r0 < linhas and 0 <= c0 < colunas):
            return []

        resultados = []
        fila = deque([(pos, 0)])
        visitados  = {pos}
        dirs = [_U, _D, _R, _L]

        while fila and len(resultados) < n:
            atual, dist = fila.popleft()
            r, c = atual
            if matriz[r][c] in tipos_alvo:
                resultados.append((atual, dist))
            for dr, dc in dirs:
                nr, nc = r+dr, c+dc
                viz = (nr, nc)
                if 0 <= nr < linhas and 0 <= nc < colunas and viz not in visitados:
                    visitados.add(viz)
                    fila.append((viz, dist+1))
        return resultados

    @staticmethod
    def bfs_mais_proxima(matriz, pos, tipos_alvo):
        """ BFS a partir de 'pos' para encontrar a célula mais próxima cujo símbolo pertence a 'tipos_alvo'.
        Devolve (celula, distancia_em_células). """
        linhas  = len(matriz)
        colunas = len(matriz[0])
        r0, c0  = pos

        if not (0 <= r0 < linhas and 0 <= c0 < colunas):
            return None, float('inf')

        fila = deque([(pos, 0)])
        visitados = {pos}
        dirs = [_U, _D, _R, _L]

        while fila:
            atual, dist = fila.popleft()
            r, c = atual
            if matriz[r][c] in tipos_alvo:
                return atual, dist
            for dr, dc in dirs:
                nr, nc = r+dr, c+dc
                viz = (nr, nc)
                if 0 <= nr < linhas and 0 <= nc < colunas and viz not in visitados:
                    visitados.add(viz)
                    fila.append((viz, dist+1))
        return None, float('inf')

    @staticmethod
    def distancia_rota_bus(rota_lista, paragem_a, paragem_b):
        """ Devolve a distância em células ao longo da rota de autocarro entre duas paragens. Suporta rotas circulares (segue para a frente).
        Devolve None se alguma paragem não for encontrada. """
        rota = [tuple(p) for p in rota_lista]
        pa, pb = tuple(paragem_a), tuple(paragem_b)

        # Encontrar o índice da célula de rota mais próxima de cada paragem
        def idx_prox(rota, ponto):
            melhor, dist_min = -1, float('inf')
            for i, cel in enumerate(rota):
                d = abs(cel[0]-ponto[0]) + abs(cel[1]-ponto[1])
                if d < dist_min:
                    dist_min, melhor = d, i
            return melhor

        ia, ib = idx_prox(rota, pa), idx_prox(rota, pb)
        if ia == -1 or ib == -1 or ia == ib:
            return None

        if ia <= ib:
            return ib - ia
        else:
            return (len(rota) - ia) + ib             

    #  --- CÁLCULO DAS TRÊS MODALIDADES ---

    def calcular_rota_carro(self, matriz, inicio, destino):
        celulas_mistas = CELULAS_PE | CELULAS_CARRO

        # Candidatos de entrada (células de estrada próximas do início)
        entradas = self.bfs_candidatos(matriz, inicio,  CELULAS_CARRO, n=4)
        saidas   = self.bfs_candidatos(matriz, destino, CELULAS_CARRO, n=4)

        if not entradas:
            raise Exception("Não foi possível encontrar estrada próxima do início.")
        if not saidas:
            raise Exception("Não foi possível encontrar estrada próxima do destino.")

        # Testar todos os pares entrada×saída e ficar com o caminho mais curto
        melhor_rota = None
        melhor_entrada = None
        melhor_saida = None
        melhor_d_ini = 0
        melhor_d_fim = 0
        melhor_custo = float('inf')

        for (entrada, d_entrada) in entradas:
            for (saida, d_saida) in saidas:
                if entrada == saida:
                    continue
                # A* com verificação de sentidos
                rota = self.a_star(matriz, entrada, saida,
                                   CELULAS_CARRO, DIRECOES_CARRO)
                if rota is None:
                    continue
                custo = len(rota) - 1 + d_entrada + d_saida
                if custo < melhor_custo:
                    melhor_custo = custo
                    melhor_rota = rota
                    melhor_entrada = entrada
                    melhor_saida = saida
                    melhor_d_ini = d_entrada
                    melhor_d_fim = d_saida

        if melhor_rota is None:
            raise Exception(
                "Não foi possível calcular rota de carro respeitando os sentidos. "
                "Verifique se existe ligação dirigida entre os pontos."
            )

        entrada, saida = melhor_entrada, melhor_saida

        inicio_walk = inicio
        if matriz[inicio[0]][inicio[1]] not in celulas_mistas:
            cel, _ = self.bfs_mais_proxima(matriz, inicio, CELULAS_PE)
            if cel:
                inicio_walk = cel

        destino_walk = destino
        if matriz[destino[0]][destino[1]] not in celulas_mistas:
            cel, _ = self.bfs_mais_proxima(matriz, destino, CELULAS_PE)
            if cel:
                destino_walk = cel

        # Percurso a pé: início -> entrada na estrada (sem restrição de sentido)
        if inicio_walk == entrada:
            rota_pe_ini, d_pe_ini = [inicio_walk], 0
        else:
            rota_pe_ini = self.a_star(matriz, inicio_walk, entrada, celulas_mistas)
            d_pe_ini = (len(rota_pe_ini)-1) if rota_pe_ini else melhor_d_ini

        # Percurso a pé: saída da estrada → destino (sem restrição de sentido)
        if destino_walk == saida:
            rota_pe_fim, d_pe_fim = [destino_walk], 0
        else:
            rota_pe_fim = self.a_star(matriz, saida, destino_walk, celulas_mistas)
            d_pe_fim = (len(rota_pe_fim)-1) if rota_pe_fim else melhor_d_fim

        # Métricas
        dist_pe_m = (d_pe_ini + d_pe_fim) * CELL_SIZE_M
        dist_carro_m = (len(melhor_rota) - 1) * CELL_SIZE_M
        dist_total_m = dist_pe_m + dist_carro_m

        t_pe_s = dist_pe_m    / WALK_SPEED_MS
        t_carro_s = dist_carro_m / CAR_SPEED_MS
        t_total_s = t_pe_s + t_carro_s

        return {
            "rota_carro":           [list(p) for p in melhor_rota],
            "ponto_entrada_carro":  list(entrada),
            "ponto_saida_carro":    list(saida),
            "rota_pe_para_carro":   [list(p) for p in (rota_pe_ini or [])],
            "rota_pe_do_carro":     [list(p) for p in (rota_pe_fim or [])],
            "distancia_pe_metros":      round(dist_pe_m,    2),
            "distancia_carro_metros":   round(dist_carro_m, 2),
            "distancia_total_metros":   round(dist_total_m, 2),
            "tempo_pe_segundos":        round(t_pe_s,    2),
            "tempo_carro_segundos":     round(t_carro_s, 2),
            "tempo_total_segundos":     round(t_total_s, 2),
            "tempo_total_minutos":      round(t_total_s / 60, 2),
        }

    # -------------------------------------------------------------------------
    def calcular_rota_pe(self, matriz, inicio, destino):

        # Ajustar início/destino ao passeio mais próximo, se necessário
        ini_pe, d_ini_off = self.bfs_mais_proxima(matriz, inicio,  CELULAS_PE)
        fim_pe, d_fim_off = self.bfs_mais_proxima(matriz, destino, CELULAS_PE)

        if ini_pe is None or fim_pe is None:
            raise Exception("Não foi possível encontrar passeio próximo do início ou destino.")

        rota = self.a_star(matriz, ini_pe, fim_pe, CELULAS_PE)
        if rota is None:
            raise Exception("Não foi possível calcular rota a pé (verifique passadeiras disponíveis).")

        dist_m = (len(rota) - 1 + d_ini_off + d_fim_off) * CELL_SIZE_M
        tempo_s = dist_m / WALK_SPEED_MS

        return {
            "rota_pe":             [list(p) for p in rota],
            "distancia_pe_metros": round(dist_m,  2),
            "tempo_pe_segundos":   round(tempo_s, 2),
            "tempo_pe_minutos":    round(tempo_s / 60, 2),
        }

    # -------------------------------------------------------------------------
    def calcular_rota_autocarro(self, matriz, inicio, destino,
                                 paragens_1, paragens_2, rota_1, rota_2):
        
        ini_pe, _ = self.bfs_mais_proxima(matriz, inicio,  CELULAS_PE)
        fim_pe, _ = self.bfs_mais_proxima(matriz, destino, CELULAS_PE)

        if ini_pe is None or fim_pe is None:
            raise Exception("Não foi possível encontrar passeio próximo do início ou destino.")

        # Estrutura: [(paragem_tuple, num_linha, rota_respetiva), ...]
        todas = ([(tuple(p), 1, rota_1) for p in paragens_1] +
                  [(tuple(p), 2, rota_2) for p in paragens_2])

        if not todas:
            raise Exception("Não existem paragens de autocarro disponíveis.")

        # Pré-calcular custo a pé de INÍCIO → cada paragem
        custo_ini = {}          # paragem_tuple → (rota_pe_obj, n_celulas)
        for paragem, linha, _ in todas:
            par_pe, _ = self.bfs_mais_proxima(matriz, paragem, CELULAS_PE)
            if par_pe is None:
                continue
            rota_p = self.a_star(matriz, ini_pe, par_pe, CELULAS_PE)
            if rota_p:
                custo_ini[paragem] = (rota_p, len(rota_p)-1)

        # Pré-calcular custo a pé de cada paragem → DESTINO
        custo_fim = {}          # paragem_tuple → (rota_pe_obj, n_celulas)
        for paragem, linha, _ in todas:
            par_pe, _ = self.bfs_mais_proxima(matriz, paragem, CELULAS_PE)
            if par_pe is None:
                continue
            rota_p = self.a_star(matriz, par_pe, fim_pe, CELULAS_PE)
            if rota_p:
                custo_fim[paragem] = (rota_p, len(rota_p)-1)

        # Iterar todos os pares válidos da mesma linha
        melhor, melhor_tempo = None, float('inf')

        for par_ini, linha_ini, rota_linha in todas:
            if par_ini not in custo_ini or par_ini not in custo_fim:
                continue

            rota_pe_ini, d_ini = custo_ini[par_ini]

            for par_fim, linha_fim, _ in todas:
                if linha_ini != linha_fim:
                    continue            # apenas mesma linha (sem transbordo)
                if par_ini == par_fim:
                    continue
                if par_fim not in custo_fim:
                    continue

                rota_pe_fim, d_fim = custo_fim[par_fim]

                # Distância do autocarro ao longo da rota real
                d_bus = self.distancia_rota_bus(rota_linha, par_ini, par_fim)
                if d_bus is None or d_bus <= 0:
                    continue

                dist_pe_m  = (d_ini + d_fim) * CELL_SIZE_M
                dist_bus_m = d_bus            * CELL_SIZE_M
                t_pe_s = dist_pe_m  / WALK_SPEED_MS
                t_bus_s = dist_bus_m / BUS_SPEED_MS
                t_total = t_pe_s + t_bus_s

                if t_total < melhor_tempo:
                    melhor_tempo = t_total
                    melhor = {
                        "paragem_embarque":    list(par_ini),
                        "paragem_desembarque": list(par_fim),
                        "linha_autocarro":     linha_ini,
                        "rota_pe_para_paragem":   [list(p) for p in rota_pe_ini],
                        "rota_pe_da_paragem":     [list(p) for p in rota_pe_fim],
                        "distancia_pe_metros":    round(dist_pe_m,  2),
                        "distancia_bus_metros":   round(dist_bus_m, 2),
                        "distancia_total_metros": round(dist_pe_m + dist_bus_m, 2),
                        "tempo_pe_segundos":      round(t_pe_s,  2),
                        "tempo_bus_segundos":     round(t_bus_s, 2),
                        "tempo_total_segundos":   round(t_total, 2),
                        "tempo_total_minutos":    round(t_total / 60, 2),
                    }

        if melhor is None:
            raise Exception("Não foi possível encontrar uma rota de autocarro válida "
                             "(paragens inacessíveis ou sem cobertura da linha).")
        return melhor

    # --- PONTO DE ENTRADA PRINCIPAL DO CÁLCULO ---

    def calcular_todas_rotas(self, matriz, inicio, destino,
                              rota_1, rota_2, paragens_1, paragens_2):
        
        resultado = {}

        # ---- Carro ----------------------------------------------------------
        try:
            res = self.calcular_rota_carro(matriz, inicio, destino)
            resultado.update(res)          # campos no nível raiz
            print(f"[AgenteRotas]: Carro → {res['distancia_total_metros']}m  "
                  f"({res['tempo_total_minutos']:.1f} min)")
        except Exception as e:
            resultado["erro_carro"] = str(e)
            print(f"[AgenteRotas]: Erro rota carro: {e}")

        # ---- A pé -----------------------------------------------------------
        try:
            res = self.calcular_rota_pe(matriz, inicio, destino)
            resultado["rota_a_pe"] = res
            print(f"[AgenteRotas]: A pé → {res['distancia_pe_metros']}m  "
                  f"({res['tempo_pe_minutos']:.1f} min)")
        except Exception as e:
            resultado["erro_pe"] = str(e)
            print(f"[AgenteRotas]: Erro rota a pé: {e}")

        # ---- Autocarro ------------------------------------------------------
        try:
            res = self.calcular_rota_autocarro(
                matriz, inicio, destino, paragens_1, paragens_2, rota_1, rota_2)
            resultado["autocarro"] = res
            print(f"[AgenteRotas]: Autocarro (linha {res['linha_autocarro']}) → "
                  f"{res['distancia_total_metros']}m  ({res['tempo_total_minutos']:.1f} min)")
        except Exception as e:
            resultado["erro_autocarro"] = str(e)
            print(f"[AgenteRotas]: Erro rota autocarro: {e}")

        return resultado


    async def setup(self):
        print(f"[AgenteRotas]: Iniciado...")
        self.jid_principal = "agenteprincipal@conversations.im"
        self.pedidos_rota_pendentes  = {}
        self.matriz = None
        self.rota_1 = []
        self.rota_2 = []
        self.paragens_1 = []
        self.paragens_2 = []
        self.conversation_matriz = None
        self.conversation_rotas_paragens  = None
        # Receivers primeiro, depois senders
        self.add_behaviour(self.GerirMensagens())
        self.add_behaviour(self.PedirMatriz())
        self.add_behaviour(self.PedirLinhasAutocarros())
        

