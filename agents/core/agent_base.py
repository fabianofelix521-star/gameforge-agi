"""
GAME FORGE AGI — Agent Base Class
Sistema de Enxame de Agentes para Criação de Jogos 3D AAA
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any
from dataclasses import dataclass, field
from enum import Enum
import time


class AgentCluster(Enum):
    ALPHA = "alpha"      # Arquitetura e Liderança
    BETA = "beta"        # Renderização e Visuais
    GAMMA = "gamma"      # Personagens e Animação
    DELTA = "delta"      # Gameplay e Sistemas
    EPSILON = "epsilon"  # Áudio e Narrativa
    ZETA = "zeta"        # Mundos e Ambientes
    ETA = "eta"          # Rede e Multiplayer
    THETA = "theta"      # Plataformas Específicas
    IOTA = "iota"        # Otimização e Qualidade
    KAPPA = "kappa"      # Pipeline e DevOps


class AgentStatus(Enum):
    IDLE = "idle"
    THINKING = "thinking"
    EXECUTING = "executing"
    COLLABORATING = "collaborating"
    DONE = "done"
    ERROR = "error"


@dataclass
class AgentMessage:
    sender_id: str
    receiver_id: str
    message_type: str
    content: Any
    timestamp: float = field(default_factory=time.time)
    priority: int = 5

    def to_dict(self) -> Dict:
        return {
            "sender": self.sender_id,
            "receiver": self.receiver_id,
            "type": self.message_type,
            "content": self.content,
            "timestamp": self.timestamp,
            "priority": self.priority,
        }


@dataclass
class AgentTask:
    task_id: str
    description: str
    required_specialties: List[str]
    engine: str
    platform: str
    priority: int
    context: Dict
    output_format: str = "code+documentation"


class GameForgeAgent(ABC):
    """Classe base para todos os 24 agentes do Game Forge AGI."""

    def __init__(
        self,
        agent_id: str,
        name: str,
        cluster: AgentCluster,
        specialties: List[str],
        supported_engines: List[str],
        commands: List[str],
    ):
        self.agent_id = agent_id
        self.name = name
        self.cluster = cluster
        self.specialties = specialties
        self.supported_engines = supported_engines
        self.commands = commands
        self.status = AgentStatus.IDLE
        self.message_inbox: List[AgentMessage] = []
        self.task_history: List[Dict] = []
        self.collaboration_partners: List[str] = []
        self._start_time = time.time()

    @abstractmethod
    def execute_task(self, task: AgentTask) -> Dict[str, Any]:
        ...

    @abstractmethod
    def get_system_prompt(self) -> str:
        ...

    def receive_message(self, message: AgentMessage) -> None:
        self.message_inbox.append(message)
        self.collaboration_partners.append(message.sender_id)

    def send_message(
        self,
        receiver_id: str,
        message_type: str,
        content: Any,
        priority: int = 5,
    ) -> AgentMessage:
        return AgentMessage(
            sender_id=self.agent_id,
            receiver_id=receiver_id,
            message_type=message_type,
            content=content,
            timestamp=time.time(),
            priority=priority,
        )

    def can_handle(self, task: AgentTask) -> bool:
        if (
            task.engine not in self.supported_engines
            and "any" not in self.supported_engines
        ):
            return False
        return any(spec in self.specialties for spec in task.required_specialties)

    def get_info(self) -> Dict:
        return {
            "id": self.agent_id,
            "name": self.name,
            "cluster": self.cluster.value,
            "specialties": self.specialties,
            "supported_engines": self.supported_engines,
            "commands": self.commands,
            "status": self.status.value,
        }

    def __repr__(self) -> str:
        return (
            f"[{self.agent_id} :: {self.name}] "
            f"Cluster: {self.cluster.value} | "
            f"Status: {self.status.value}"
        )
