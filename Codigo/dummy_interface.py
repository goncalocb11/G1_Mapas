import json
import uuid
from spade.agent import Agent
from spade.behaviour import OneShotBehaviour, CyclicBehaviour
from spade.message import Message

class DummyInterfaceAgent(Agent):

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
            print(f"[DummyInterface]: Pedido de matriz, enviado ao AgentePrincipal.")

# ---------------------------------------------------------------------------------------------------------       
    class ReceberMatriz(CyclicBehaviour):
        async def run(self):
            resposta = await self.receive(timeout=30)

            if not resposta:
                print("[DummyInterface]: Não recebi uma resposta_matriz por parte do AgentePrincipal.")
                return

            ontology = resposta.get_metadata("ontology")
            conv_id = resposta.get_metadata("conversation-id")

            if ontology != "resposta_matriz":
                print("[DummyInterface]: Mensagem ignorada.")
                return

            if conv_id != self.agent.conversation_matriz:
                print("[DummyInterface]: resposta_matriz ignorada porque o conversation-id não corresponde.")
                return

            dados = json.loads(resposta.body)

            self.agent.matriz = dados["matriz"]
            self.agent.legenda = dados["legenda"]


            # Serve para fazer print
            matriz = self.agent.matriz
            legenda = self.agent.legenda

            print("[DummyInterface]: Matriz recebida com sucesso.")
            print("[DummyInterface]: Legenda recebida com sucesso.")

            #print(f"\nDimensão da matriz: {len(matriz)} linhas x {len(matriz[0])} colunas")

            # --- Print da matriz ---
            #print("\n[DummyInterface]: Matriz:")
            #header = "    " + " ".join(f"{c:2}" for c in range(len(matriz[0])))
            #print(header)
            #print("   " + "-" * (3 * len(matriz[0])))
            #for i, linha in enumerate(matriz):
            #    linha_formatada = " ".join(f"{celula:2}" for celula in linha)
            #    print(f"{i:2} | {linha_formatada}")

            # --- Print das legendas ---
            #print("\n[DummyInterface]: Legendas:")
            #for simbolo, significado in legenda.items():
            #    print(f"{simbolo}: {significado}")

            self.agent.add_behaviour(self.agent.ReceberRotasParagens())
            self.agent.add_behaviour(self.agent.PedirRotasParagens())
            self.kill()

# ---------------------------------------------------------------------------------------------------------
    class PedirRotasParagens(OneShotBehaviour):
        async def run(self):
            conversation_id = f"pedido_rotas_paragens_{uuid.uuid4().hex[:8]}"
            self.agent.conversation_rotas_paragens = conversation_id

            pedido = Message(to=self.agent.jid_principal)
            pedido.set_metadata("performative", "request")
            pedido.set_metadata("ontology", "pedido_coord")
            pedido.set_metadata("conversation-id", conversation_id)
            pedido.body = json.dumps({"tipo": "rotas_paragens"}, ensure_ascii=False)

            await self.send(pedido)
            print("[DummyInterface]: Pedido de rotas e paragens enviado ao AgentePrincipal.")

# ---------------------------------------------------------------------------------------------------------       
    class ReceberRotasParagens(CyclicBehaviour):
        async def run(self):
            resposta = await self.receive(timeout=30)

            if not resposta:
                print("[DummyInterface]: Não recebi uma resposta_coord por parte do AgentePrincipal.")
                return

            ontology = resposta.get_metadata("ontology")
            conv_id = resposta.get_metadata("conversation-id")

            if ontology != "resposta_coord":
                print("[DummyInterface]: Mensagem ignorada.")
                return

            if conv_id != self.agent.conversation_rotas_paragens:
                print("[DummyInterface]: resposta_coord ignorada porque o conversation-id não corresponde.")
                return

            dados = json.loads(resposta.body)

            self.agent.rota_1 = dados.get("rota_1", [])
            self.agent.rota_2 = dados.get("rota_2", [])
            self.agent.paragens_1 = dados.get("paragens_1", [])
            self.agent.paragens_2 = dados.get("paragens_2", [])

            # Serve para fazer print 
            rota_1 = self.agent.rota_1 
            rota_2 = self.agent.rota_2
            paragens_1 = self.agent.paragens_1 
            paragens_2 = self.agent.paragens_2

            print("[DummyInterface]: Rotas de Autocarros recebidas com sucesso.")
            print("[DummyInterface]: Paragens de Autocarros recebidas com sucesso.")

            # --- Print das Rotas ---
            #print("\n[DummyInterface]: ROTA AUTOCARRO 1:")
            #for i, posicao in enumerate(rota_1, start=1):
            #    print(f"{i}: {posicao}")
            #print("\n[DummyInterface]: ROTA AUTOCARRO 2:")
            #for i, posicao in enumerate(rota_2, start=1):
            #    print(f"{i}: {posicao}")

            # --- Print das Paragens ---
            #print("\n[DummyInterface]: PARAGENS AUTOCARRO 1:")
            #for i, paragem in enumerate(paragens_1, start=1):
            #    print(f"Paragem {i}: {paragem}")
            #print("\n[DummyInterface]: PARAGENS AUTOCARRO 2:")
            #for i, paragem in enumerate(paragens_2, start=1):
            #    print(f"Paragem {i}: {paragem}")
            
            print(f"---------------------------------------------------------------------------------------------------------")
            self.kill()
            await self.agent.stop()
# ---------------------------------------------------------------------------------------------------------  
    async def setup(self):
        print(f"---------------------------------------------------------------------------------------------------------")
        print(f"[DummyInterface]: Iniciado...")
        self.jid_principal = "agenteprincipal@conversations.im"
        self.conversation_matriz = None
        self.matriz = None
        self.legenda = None
        self.conversation_rotas_paragens = None
        self.rota_1 = []
        self.rota_2 = []
        self.paragens_1 = []
        self.paragens_2 = []
        self.add_behaviour(self.ReceberMatriz())
        self.add_behaviour(self.PedirMatriz())