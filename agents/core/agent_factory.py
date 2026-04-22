"""GAME FORGE AGI — Generic agent factory.

Cria instâncias concretas a partir do registry, evitando 24 arquivos boilerplate.
Cada agente especializado pode sobrescrever este comportamento criando seu
próprio módulo no cluster correspondente.
"""

from typing import Dict, Any, List
from agents.core.agent_base import (
    GameForgeAgent, AgentTask, AgentCluster, AgentStatus
)
from agents.core.agent_registry import AGENT_REGISTRY


class GenericForgeAgent(GameForgeAgent):
    """Implementação default usada quando não há especialização própria."""

    def __init__(self, meta: Dict[str, Any]):
        super().__init__(
            agent_id=meta["id"],
            name=meta["name"],
            cluster=meta["cluster"],
            specialties=meta["specialties"],
            supported_engines=meta["engines"],
            commands=meta["commands"],
        )
        self._role = meta["role"]

    def get_system_prompt(self) -> str:
        cmds = ", ".join(self.commands)
        specs = ", ".join(self.specialties)
        return (
            f"Você é {self.name} ({self.agent_id}) do cluster "
            f"{self.cluster.value.upper()} no GAME FORGE AGI.\n"
            f"Papel: {self._role}\n"
            f"Especialidades: {specs}\n"
            f"Engines suportadas: {', '.join(self.supported_engines)}\n"
            f"Comandos: {cmds}\n\n"
            "Regras: gere código funcional e completo (nunca pseudocódigo), "
            "comente em português, siga padrões AAA, indique colaborações "
            "explícitas com outros agentes quando necessário."
        )

    def execute_task(self, task: AgentTask) -> Dict[str, Any]:
        self.status = AgentStatus.EXECUTING
        result = {
            "type": "agent_output",
            "agent_id": self.agent_id,
            "agent_name": self.name,
            "cluster": self.cluster.value,
            "role": self._role,
            "task_id": task.task_id,
            "engine": task.engine,
            "platform": task.platform,
            "system_prompt": self.get_system_prompt(),
            "plan": self._build_plan(task),
        }
        self.status = AgentStatus.DONE
        return result

    def _build_plan(self, task: AgentTask) -> List[str]:
        return [
            f"Analisar requisitos: {task.description}",
            f"Selecionar técnicas em {', '.join(self.specialties[:3])}",
            f"Entregar artefato no formato {task.output_format}",
            "Documentar decisões e próximos passos",
        ]


def build_all_agents() -> List[GameForgeAgent]:
    """Constrói os 24 agentes a partir do registry."""
    # Importa subclasses especializadas se existirem
    from agents.alpha_cluster.forge_master import ForgeMasterAgent

    specialized = {
        "AGENT-001": ForgeMasterAgent,
    }

    agents: List[GameForgeAgent] = []
    for meta in AGENT_REGISTRY:
        cls = specialized.get(meta["id"])
        agents.append(cls() if cls else GenericForgeAgent(meta))
    return agents
