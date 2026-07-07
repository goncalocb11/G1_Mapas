import json
import uuid
from spade.agent import Agent
from spade.behaviour import OneShotBehaviour, CyclicBehaviour
from spade.message import Message


class DummyPassageiroAgent(Agent):

#---------------------------------------------------------------------------------------------------------
    class PedirRota(OneShotBehaviour):
        async def run(self):
            conversation_id = f"pedido_rota_{uuid.uuid4().hex[:8]}"
            self.agent.conversation_rota = conversation_id

            inicio  = (6, 0)
            destino = (11, 10)

            pedido = Message(to=self.agent.jid_principal)
            pedido.set_metadata("performative",    "request")
            pedido.set_metadata("ontology",        "pedido_rota")
            pedido.set_metadata("conversation-id", conversation_id)
            pedido.body = json.dumps({"tipo": "todos", "inicio": list(inicio),"destino": list(destino)}, ensure_ascii=False)

            await self.send(pedido)
            print(f"[DummyPassageiro]: Pedido de rota enviado.")
            print(f"[DummyPassageiro]: Início: {inicio} → Destino: {destino}")

#---------------------------------------------------------------------------------------------------------
    class ReceberRota(CyclicBehaviour):
        async def run(self):
            resposta = await self.receive(timeout=60)

            if not resposta:
                print("[DummyPassageiro]: Não recebi uma resposta_rota por parte do AgentePrincipal.")
                return

            ontology = resposta.get_metadata("ontology")
            conv_id  = resposta.get_metadata("conversation-id")

            if ontology != "resposta_rota":
                print("[DummyPassageiro]: Mensagem ignorada.")
                return
            
            if conv_id != self.agent.conversation_rota:
                print("[DummyPassageiro]: resposta_rota ignorada porque o conversation-id não corresponde.")
                return
            
            dados = json.loads(resposta.body)

            if not dados.get("sucesso"):
                print(f"[DummyPassageiro]: Erro ao calcular rota: {dados.get('erro')}")
                await self.agent.stop()
                return

            # ----------------------------------------------------------------
            # MODALIDADE 1 — CARRO
            # ----------------------------------------------------------------
            if "rota_carro" in dados:
                print(f"\n===========================")
                print(" ==== MODALIDADE: CARRO ==== ")
                print(" =========================== ")
                print(f"  Entrada na estrada : {dados['ponto_entrada_carro']}")
                print(f"  Saída da estrada   : {dados['ponto_saida_carro']}")
                print(f"  Distância a pé     : {dados['distancia_pe_metros']} m")
                print(f"  Distância de carro : {dados['distancia_carro_metros']} m")
                print(f"  Distância total    : {dados['distancia_total_metros']} m")
                print(f"  Tempo a pé         : {dados['tempo_pe_segundos']} s")
                print(f"  Tempo de carro     : {dados['tempo_carro_segundos']} s")
                print(f"  Tempo total        : {dados['tempo_total_segundos']} s")
                print(f"({dados['tempo_total_minutos']:.2f} min)")

                # --- Caminho completo: a pé → carro → a pé ---
                caminho_carro = []
                caminho_carro += dados.get("rota_pe_para_carro", [])

                # --- Caminho do passeio ao carro --- 
                rota_carro = dados.get("rota_carro", [])
                if caminho_carro and rota_carro and caminho_carro[-1] == rota_carro[0]:
                    caminho_carro += rota_carro[1:]
                else:
                    caminho_carro += rota_carro

                # --- Caminho do carro para o passeio ---
                rota_pe_fim = dados.get("rota_pe_do_carro", [])
                if caminho_carro and rota_pe_fim and caminho_carro[-1] == rota_pe_fim[0]:
                    caminho_carro += rota_pe_fim[1:]
                else:
                    caminho_carro += rota_pe_fim

                print(f"\n  Caminho completo ({len(caminho_carro)} células):")
                print(f"    A pé até à estrada : {dados.get('rota_pe_para_carro', [])}")
                print(f"    De carro           : {dados['rota_carro']}")
                print(f"    A pé até ao destino: {dados.get('rota_pe_do_carro', [])}")

            elif "erro_carro" in dados:
                print(f"[DummyPassageiro]: não foi possível calcular Rota de Carro — {dados['erro_carro']}")

            # ----------------------------------------------------------------
            # MODALIDADE 2 — A PÉ
            # ----------------------------------------------------------------
            if "rota_a_pe" in dados:
                pe = dados["rota_a_pe"]
                print(f"\n===========================")
                print("  MODALIDADE: A PÉ")
                print("===========================")
                print(f"  Distância total    : {pe['distancia_pe_metros']} m")
                print(f"  Tempo total        : {pe['tempo_pe_segundos']} s")
                print(f"  ({pe['tempo_pe_minutos']:.2f} min)")
                print(f"\nCaminho completo ({len(pe['rota_pe'])} células):")
                print(f"  {pe['rota_pe']}")

            elif "erro_pe" in dados:
                print(f" [DummyPassageiro]: não foi possível calcular Rota a pé — {dados['erro_pe']}")

            # ----------------------------------------------------------------
            # MODALIDADE 3 — AUTOCARRO
            # ----------------------------------------------------------------
            if "autocarro" in dados:
                bus = dados["autocarro"]
                print(f"\n===========================")
                print(" ==== MODALIDADE: AUTOCARRO ====")
                print("===========================")
                print(f"  Linha              : {bus['linha_autocarro']}")
                print(f"  Paragem embarque   : {bus['paragem_embarque']}")
                print(f"  Paragem desembarque: {bus['paragem_desembarque']}")
                print(f"  Distância a pé     : {bus['distancia_pe_metros']} m")
                print(f"  Distância autocarro: {bus['distancia_bus_metros']} m")
                print(f"  Distância total    : {bus['distancia_total_metros']} m")
                print(f"  Tempo a pé         : {bus['tempo_pe_segundos']} s")
                print(f"  Tempo autocarro    : {bus['tempo_bus_segundos']} s")
                print(f"  Tempo total        : {bus['tempo_total_segundos']} s")
                print(f"({bus['tempo_total_minutos']:.2f} min)")

                print(f"\n  Caminho completo:")
                print(f"    A pé até à paragem  : {bus['rota_pe_para_paragem']}")
                print(f"    [Autocarro linha {bus['linha_autocarro']}]: ")
                print(f"{bus['paragem_embarque']} → {bus['paragem_desembarque']}")
                print(f"    A pé até ao destino : {bus['rota_pe_da_paragem']}")

            elif "erro_autocarro" in dados:
                print(f"\n===========================")
                print(f"  [DummyPassageiro]: não foi possível calcular a Rota dos Autocarros — {dados['erro_autocarro']}")

            # ----------------------------------------------------------------
            # RESUMO COMPARATIVO
            # ----------------------------------------------------------------
            print(f"\n===========================")
            print("  RESUMO COMPARATIVO")
            print("===========================")

            opcoes = []
            if "tempo_total_minutos" in dados:
                opcoes.append(("Carro", dados["tempo_total_minutos"], dados["distancia_total_metros"]))

            if "rota_a_pe" in dados:
                opcoes.append(("A pé", dados["rota_a_pe"]["tempo_pe_minutos"], dados["rota_a_pe"]["distancia_pe_metros"]))

            if "autocarro" in dados:
                opcoes.append(("Autocarro", dados["autocarro"]["tempo_total_minutos"], dados["autocarro"]["distancia_total_metros"]))

            for nome, minutos, metros in sorted(opcoes, key=lambda x: x[1]):
                print(f"  {nome:<12} {minutos:6.1f} min   {metros:8.0f} m")

            if opcoes:
                mais_rapido = min(opcoes, key=lambda x: x[1])
                print(f"\n -> Opção mais rápida: {mais_rapido[0]} ({mais_rapido[1]:.1f} min)")

            print("===========================")

            await self.agent.stop()

    async def setup(self):
        print(f"[DummyPassageiro]: Iniciado...")
        self.jid_principal = "agenteprincipal@conversations.im"
        self.conversation_rota = None
        self.add_behaviour(self.PedirRota())
        self.add_behaviour(self.ReceberRota())
