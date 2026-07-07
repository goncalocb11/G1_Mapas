import json
import uuid
from spade.agent import Agent
from spade.behaviour import OneShotBehaviour, CyclicBehaviour
from spade.message import Message

class DummySemaforoAgent(Agent):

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
            print(f"[DummySemaforo]: Pedido de matriz enviado ao AgentePrincipal.")

# ---------------------------------------------------------------------------------------------------------       
    class ReceberMatriz(CyclicBehaviour):
        async def run(self):
            resposta = await self.receive(timeout=30)

            if not resposta:
                print("[DummySemaforo]: Não recebi uma resposta_matriz por parte do AgentePrincipal.")
                return

            ontology = resposta.get_metadata("ontology")
            conv_id = resposta.get_metadata("conversation-id")

            if ontology != "resposta_matriz":
                print("[DummySemaforo]: Mensagem ignorada.")
                return

            if conv_id != self.agent.conversation_matriz:
                print("[DummySemaforo]: resposta_matriz ignorada porque o conversation-id não corresponde.")
                return

            dados = json.loads(resposta.body)

            self.agent.matriz = dados["matriz"]
            self.agent.legenda = dados["legenda"]

            matriz = self.agent.matriz
            legenda = self.agent.legenda

            print("[DummySemaforo]: Matriz recebida com sucesso.")
            print("[DummySemaforo]: Legenda recebida com sucesso.")

            print(f"Dimensão da matriz: {len(matriz)} linhas x {len(matriz[0])} colunas")

            # --- Print da matriz --- 
            #print("\n[DummySemaforo]: Matriz:")
            #header = "    " + " ".join(f"{c:2}" for c in range(len(matriz[0])))
            #print(header)
            #print("   " + "-" * (3 * len(matriz[0])))
            #for i, linha in enumerate(matriz):
            #    linha_formatada = " ".join(f"{celula:2}" for celula in linha)
            #    print(f"{i:2} | {linha_formatada}")

            # --- Print das legendas ---
            #print("\n[DummySemaforo]: Legenda:")
            #for simbolo, significado in legenda.items():
            #    print(f"{simbolo}: {significado}")

            #Isto faz com que nao haja pedidos ao msm tempo
            self.agent.add_behaviour(self.agent.ReceberAdjacenciasSemaforos())
            self.agent.add_behaviour(self.agent.PedirAdjacenciasSemaforos())
            self.kill()

# ---------------------------------------------------------------------------------------------------------
    class PedirAdjacenciasSemaforos(OneShotBehaviour):
        async def run(self):
            conversation_id = f"pedido_semaforos_{uuid.uuid4().hex[:8]}"
            self.agent.conversation_semaforos = conversation_id

            pedido = Message(to=self.agent.jid_principal)
            pedido.set_metadata("performative", "request")
            pedido.set_metadata("ontology", "pedido_semaforos")
            pedido.set_metadata("conversation-id", conversation_id)
            pedido.body = json.dumps({"pedido": "adjacencias_semaforos"}, ensure_ascii=False)

            await self.send(pedido)
            print(f"\n[DummySemaforo]: Pedido de adjacencias de Semáforos enviado ao AgentePrincipal.")

# ---------------------------------------------------------------------------------------------------------
    class ReceberAdjacenciasSemaforos(CyclicBehaviour):
        async def run(self):
            resposta = await self.receive(timeout=10)

            if not resposta:
                print("[DummySemaforo]: Não recebi uma resposta_semaforos por parte do AgentePrincipal.")
                return

            ontology = resposta.get_metadata("ontology")
            conv_id = resposta.get_metadata("conversation-id")

            if ontology != "resposta_semaforos":
                print("[DummySemaforo]: Mensagem ignorada.")
                return

            if conv_id != self.agent.conversation_semaforos:
                print("[DummySemaforo]: A resposta_semaforos foi ignorada porque o conversation-id não corresponde.")
                return
            
            dados = json.loads(resposta.body)
            adjacencias = dados.get("adjacencias_semaforos", [])

            self.agent.adjacencias_semaforos = adjacencias

            print("[DummySemaforo]: Adjacências dos semáforos recebidas com sucesso.")

            # --- print dos semaforos ---
            print("\n[DummySemaforo]: Adjacências dos semáforos recebidas:\n")
            for i, regra in enumerate(adjacencias, start=1):
                verdes = regra.get("verde", [])
                vermelhos = regra.get("vermelho", [])

                print(f"Regra {i}:")
                print(f"  Podem ficar verdes: {verdes}")
                print(f"  Devem ficar vermelhos: {vermelhos}")
                print()

            print("---------------------------------------------------------------------------------------------------------")
            self.kill()
            await self.agent.stop()

# ---------------------------------------------------------------------------------------------------------
    async def setup(self):
        print(f"[DummySemaforo]: Iniciado...")
        self.jid_principal = "agenteprincipal@conversations.im"
        self.conversation_matriz = None
        self.conversation_semaforos = None
        self.matriz = None
        self.legenda = None
        self.adjacencias_semaforos = []
        self.add_behaviour(self.ReceberMatriz())
        self.add_behaviour(self.PedirMatriz())