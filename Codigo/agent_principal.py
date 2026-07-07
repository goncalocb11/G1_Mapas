import spade 
import json
from spade.agent import Agent
from spade.behaviour import CyclicBehaviour
from spade.message import Message

class AgentePrincipal(Agent):
    class GerirPedidos(CyclicBehaviour):

# ---------------------------------------------------------------------------------------------------------
        async def run(self):
            msg = await self.receive(timeout=10)

            if not msg:
                return
            
            ontology = msg.get_metadata("ontology")
            conversation_id = msg.get_metadata("conversation-id")

            if ontology == "pedido_matriz":
                await self.tratar_pedido_mapa(msg, conversation_id)

            elif ontology == "resposta_mapa":
                await self.tratar_resposta_mapa(msg, conversation_id)

            elif ontology == "pedido_semaforos":
                await self.tratar_pedido_semaforos(msg, conversation_id)

            elif ontology == "resposta_semaforos":
                await self.tratar_resposta_semaforos(msg, conversation_id)

            elif ontology == "pedido_coord":
                await self.tratar_pedido_coord(msg, conversation_id)

            elif ontology == "resposta_coord":
                await self.tratar_resposta_coord(msg, conversation_id)

            elif ontology == "pedido_rota":
                await self.tratar_pedido_rota(msg, conversation_id)

            elif ontology == "resposta_rota":
                await self.tratar_resposta_rota(msg, conversation_id)

            else:
                print(f"[AgentePrincipal]: Mensagem ignorada. Ontology recebida: {ontology}")

# ---------------------------------------------------------------------------------------------------------
        async def tratar_pedido_mapa(self, msg, conversation_id):
            remetente_dummy = str(msg.sender)

            if not conversation_id:
                conversation_id = f"pedido_{len(self.agent.pedidos_matriz_pendentes) + 1}"

            if conversation_id in self.agent.pedidos_matriz_pendentes:
                print(f"[AgentePrincipal]: Pedido duplicado ignorado.")
                return

            self.agent.pedidos_matriz_pendentes[conversation_id] = remetente_dummy

            pedido_mapa = Message(to=self.agent.jid_mapa)
            pedido_mapa.set_metadata("performative", "request")
            pedido_mapa.set_metadata("ontology", "pedido_mapa")
            pedido_mapa.set_metadata("conversation-id", conversation_id)
            pedido_mapa.body = json.dumps({"pedido": "enviar_matriz"}, ensure_ascii=False)

            await self.send(pedido_mapa)
            print(f"[AgentePrincipal]: O pedido de matriz do {remetente_dummy} foi enviado ao AgenteMapa.")

# ---------------------------------------------------------------------------------------------------------
        async def tratar_resposta_mapa(self, msg, conversation_id):
            if not conversation_id:
                print("[AgentePrincipal]: resposta_mapa sem conversation-id.")
                return

            if conversation_id not in self.agent.pedidos_matriz_pendentes:
                print("[AgentePrincipal]: resposta_mapa sem pedido de matriz pendente.")
                return
            
            dados = json.loads(msg.body)

            self.agent.matriz = dados["matriz"]
            self.agent.legenda = dados["legenda"]
            
            destinatario_dummy = self.agent.pedidos_matriz_pendentes.pop(conversation_id)

            resposta_dummy = Message(to=destinatario_dummy)
            resposta_dummy.set_metadata("performative", "inform")
            resposta_dummy.set_metadata("ontology", "resposta_matriz")
            resposta_dummy.set_metadata("conversation-id", conversation_id)
            resposta_dummy.body = json.dumps(dados, ensure_ascii=False)

            await self.send(resposta_dummy)

            print(f"[AgentePrincipal]: A matriz já foi recebida por parte do AgenteMapa e enviada para {destinatario_dummy}")

# ---------------------------------------------------------------------------------------------------------
        async def tratar_pedido_semaforos(self, msg, conversation_id):
            remetente_semaforo = str(msg.sender)

            if not conversation_id:
                conversation_id = f"pedido_semaforos_{len(self.agent.pedidos_semaforos_pendentes) + 1}"

            if conversation_id in self.agent.pedidos_semaforos_pendentes:
                print(f"[AgentePrincipal]: O pedido_semaforos permanece duplicado logo foi ignorado.")
                return

            self.agent.pedidos_semaforos_pendentes[conversation_id] = remetente_semaforo

            pedido_mapa = Message(to=self.agent.jid_mapa)
            pedido_mapa.set_metadata("performative", "request")
            pedido_mapa.set_metadata("ontology", "pedido_semaforos")
            pedido_mapa.set_metadata("conversation-id", conversation_id)
            pedido_mapa.body = json.dumps({"pedido": "enviar_adjacencias_semaforos"}, ensure_ascii=False)

            await self.send(pedido_mapa)

            print(f"[AgentePrincipal]: Foi recebido um pedido_semaforos por parte do {remetente_semaforo} e ja foi enviado ao AgenteMapa.")

# ---------------------------------------------------------------------------------------------------------
        async def tratar_resposta_semaforos(self, msg, conversation_id):
            if not conversation_id:
                print("[AgentePrincipal]: resposta_semaforos sem conversation-id.")
                return

            if conversation_id not in self.agent.pedidos_semaforos_pendentes:
                print("[AgentePrincipal]: resposta_semaforos sem pedido pendente.")
                return

            dados = json.loads(msg.body)

            destinatario_semaforo = self.agent.pedidos_semaforos_pendentes.pop(conversation_id)

            resposta_semaforo = Message(to=destinatario_semaforo)
            resposta_semaforo.set_metadata("performative", "inform")
            resposta_semaforo.set_metadata("ontology", "resposta_semaforos")
            resposta_semaforo.set_metadata("conversation-id", conversation_id)
            resposta_semaforo.body = json.dumps({
                "adjacencias_semaforos": dados.get("adjacencias_semaforos", [])
            }, ensure_ascii=False)

            await self.send(resposta_semaforo)

            print(f"[AgentePrincipal]: adjacências dos semáforos enviadas para {destinatario_semaforo}.")

# ---------------------------------------------------------------------------------------------------------
        async def tratar_pedido_coord(self, msg, conversation_id):
            remetente_posto = str(msg.sender)

            if not conversation_id:
                conversation_id = f"pedido_coord_{len(self.agent.pedidos_coord_pendentes) + 1}"

            if conversation_id in self.agent.pedidos_coord_pendentes:
                print("[AgentePrincipal]: pedido_coord duplicado ignorado.")
                return

            self.agent.pedidos_coord_pendentes[conversation_id] = remetente_posto

            pedido_mapa = Message(to=self.agent.jid_mapa)
            pedido_mapa.set_metadata("performative", "request")
            pedido_mapa.set_metadata("ontology", "pedido_coord")
            pedido_mapa.set_metadata("conversation-id", conversation_id)
            pedido_mapa.body = msg.body
            
            await self.send(pedido_mapa)

            print(f"[AgentePrincipal]: pedido_coord recebido de {remetente_posto} e enviado ao AgenteMapa.")

# ---------------------------------------------------------------------------------------------------------
        async def tratar_resposta_coord(self, msg, conversation_id):
            if not conversation_id:
                print("[AgentePrincipal]: resposta_coord sem conversation-id.")
                return

            if conversation_id not in self.agent.pedidos_coord_pendentes:
                print("[AgentePrincipal]: resposta_coord sem pedido pendente.")
                return

            dados = json.loads(msg.body)

            destinatario_posto = self.agent.pedidos_coord_pendentes.pop(conversation_id)

            resposta_posto = Message(to=destinatario_posto)
            resposta_posto.set_metadata("performative", "inform")
            resposta_posto.set_metadata("ontology", "resposta_coord")
            resposta_posto.set_metadata("conversation-id", conversation_id)
            resposta_posto.body = json.dumps({
                "estacoes": dados.get("estacoes", []),
                "rota_1": dados.get("rota_1", []),
                "rota_2": dados.get("rota_2", []),
                "paragens_1": dados.get("paragens_1", []),
                "paragens_2": dados.get("paragens_2", [])
            }, ensure_ascii=False)

            await self.send(resposta_posto)

            print(f"[AgentePrincipal]: coordenadas das estações enviadas para {destinatario_posto}.")

# ---------------------------------------------------------------------------------------------------------
        async def tratar_pedido_rota(self, msg, conversation_id):
            remetente_dummy = str(msg.sender)

            if not conversation_id:
                conversation_id = f"pedido_rota_{len(self.agent.pedidos_rota_pendentes) + 1}"

            if conversation_id in self.agent.pedidos_rota_pendentes:
                print(f"[AgentePrincipal]: pedido_rota duplicado ignorado.")
                return

            self.agent.pedidos_rota_pendentes[conversation_id] = remetente_dummy

            pedido_rotas = Message(to=self.agent.jid_rotas)
            pedido_rotas.set_metadata("performative",    "request")
            pedido_rotas.set_metadata("ontology",        "pedido_rota")
            pedido_rotas.set_metadata("conversation-id", conversation_id)
            pedido_rotas.body = msg.body      # reencaminhar o corpo intacto

            await self.send(pedido_rotas)
            print(f"[AgentePrincipal]: pedido_rota de {remetente_dummy} encaminhado ao AgenteRotas.")

 # ---------------------------------------------------------------------------------------------------------
        async def tratar_resposta_rota(self, msg, conversation_id):
            if not conversation_id or conversation_id not in self.agent.pedidos_rota_pendentes:
                print(f"[AgentePrincipal]: resposta_rota sem pedido pendente. ID: {conversation_id}")
                return

            destinatario_dummy = self.agent.pedidos_rota_pendentes.pop(conversation_id)

            resposta_dummy = Message(to=destinatario_dummy)
            resposta_dummy.set_metadata("performative",    "inform")
            resposta_dummy.set_metadata("ontology",        "resposta_rota")
            resposta_dummy.set_metadata("conversation-id", conversation_id)
            resposta_dummy.body = msg.body

            await self.send(resposta_dummy)

            print(f"[AgentePrincipal]: resposta_rota enviada para {destinatario_dummy}.")

# ---------------------------------------------------------------------------------------------------------
    async def setup(self):
        print(f"[AgentePrincipal]: Iniciado...")

        self.jid_mapa = "agentemapa@conversations.im"
        self.jid_rotas = "agenterota@conversations.im"
        self.pedidos_matriz_pendentes = {}
        self.pedidos_rota_pendentes = {}
        self.pedidos_semaforos_pendentes = {}
        self.pedidos_coord_pendentes = {}
        self.matriz = None
        self.legenda = None
        self.rota_1 = []
        self.rota_2 = []
        self.paragens_1 = []
        self.paragens_2 = []
        self.estacoes = []
        self.add_behaviour(self.GerirPedidos())