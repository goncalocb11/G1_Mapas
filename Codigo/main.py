import spade
import asyncio
from agent_map import AgenteMapa
from agent_principal import AgentePrincipal
from dummy_interface import DummyInterfaceAgent
from dummy_Semaforos import DummySemaforoAgent
from dummy_Postos import DummyPostosAgent
from agent_rotas import AgenteRotas
from dummy_Passageiros import DummyPassageiroAgent
from dummy_veiculos import DummyVeiculoAgent

async def main():
    agente_principal = AgentePrincipal("agenteprincipal@conversations.im", "principal123")
    await agente_principal.start(auto_register=False)

    agente_mapa = AgenteMapa("agentemapa@conversations.im", "mapa123")
    await agente_mapa.start(auto_register=False)

    agente_rotas = AgenteRotas("agenterota@conversations.im", "rota123")
    await agente_rotas.start(auto_register=False)

    dummy_interface = DummyInterfaceAgent("dummyinterface@conversations.im", "interface123")
    await dummy_interface.start(auto_register=False)

    dummy_semaforo = DummySemaforoAgent("dummysemaforo@conversations.im", "semaforo123")
    await dummy_semaforo.start(auto_register=False)

    dummy_posto = DummyPostosAgent("dummyposto@conversations.im", "posto123")
    await dummy_posto.start(auto_register=False)
    
    dummy_passageiros = DummyPassageiroAgent("dummypassageiro@conversations.im", "passageiro123")
    await dummy_passageiros.start(auto_register=False)
    
    dummy_veiculos = DummyVeiculoAgent("dummyveiculo@conversations.im", "veiculo123")
    await dummy_veiculos.start(auto_register=False)



    await asyncio.sleep(30)

    await agente_mapa.stop()
    await agente_principal.stop()
    await dummy_posto.stop()
    await agente_rotas.stop()
    await dummy_passageiros.stop()
    
if __name__ == "__main__":
    spade.run(main())
