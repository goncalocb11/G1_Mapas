import json
import uuid
from spade.agent import Agent
from spade.behaviour import OneShotBehaviour, CyclicBehaviour
from spade.message import Message

class DummyPostosAgent(Agent):

# ---------------------------------------------------------------------------------------------------------
    class PedirCoordEstacoes(OneShotBehaviour):
        async def run(self):
            conversation_id = f"pedido_coord_{uuid.uuid4().hex[:8]}"
            self.agent.conversation_coord = conversation_id

            pedido = Message(to=self.agent.jid_principal)
            pedido.set_metadata("performative", "request")
            pedido.set_metadata("ontology", "pedido_coord")
            pedido.set_metadata("conversation-id", conversation_id)
            pedido.body = json.dumps({"tipo": "estacoes"}, ensure_ascii=False)

            await self.send(pedido)
            print(f"[DummyPostos]: Pedido de coordenadas das estações, enviado ao AgentePrincipal.")

# ---------------------------------------------------------------------------------------------------------       
    class ReceberCoordEstacoes(CyclicBehaviour):
        async def run(self):
            resposta = await self.receive(timeout=30)

            if not resposta:
                print("[DummyPostos]: Não recebi uma resposta_coord por parte do AgentePrincipal.")
                return

            ontology = resposta.get_metadata("ontology")
            conv_id = resposta.get_metadata("conversation-id")

            if ontology != "resposta_coord":
                print("[DummyPostos]: Mensagem ignorada.")
                return

            if conv_id != self.agent.conversation_coord:
                print("[DummyPostos]: resposta_coord ignorada porque o conversation-id não corresponde.")
                return

            dados = json.loads(resposta.body)

            self.agent.estacoes = dados["estacoes"]

            # Serve para fazer print
            estacoes = self.agent.estacoes

            print("[DummyPostos]: Coordenadas de Estações recebida com sucesso.")

            # --- Print das Estações ---
            #print("\n[DummyPostos]: ESTAÇÕES DE CARREGAMENTO:")
            #for i, estacao in enumerate(estacoes, start=1):
            #    print(f"Estação {i}: {estacao}")

            print(f"---------------------------------------------------------------------------------------------------------")
            await self.agent.stop()

# ---------------------------------------------------------------------------------------------------------  
    async def setup(self):
        print(f"[DummyPostos]: Iniciado...")
        self.jid_principal = "agenteprincipal@conversations.im"
        self.conversation_coord = None
        self.estacoes = []
        self.rota_2 = []
        self.add_behaviour(self.PedirCoordEstacoes())
        self.add_behaviour(self.ReceberCoordEstacoes())