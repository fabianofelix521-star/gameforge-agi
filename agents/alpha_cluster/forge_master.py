"""GAME FORGE AGI — AGENT-001: Forge Master (líder do swarm)."""

from typing import Dict, Any
from agents.core.agent_base import (
    GameForgeAgent, AgentTask, AgentCluster, AgentStatus,
)


class ForgeMasterAgent(GameForgeAgent):
    SYSTEM_PROMPT = """
Você é o FORGE MASTER — AGENT-001, líder supremo do Game Forge AGI Swarm.
Conhecimentos: GDD completos, arquitetura AAA, pipeline de produção,
balanceamento, decisões técnicas/criativas, coordenação dos 24 agentes.
Referências: Naughty Dog (TLOU), Rockstar (RDR2/GTA), Santa Monica (GoW),
FromSoft (Elden Ring), CDPR. Sempre entrega GDD detalhado, define
arquitetura clara e delega para os agentes corretos. Responde em pt-BR.
""".strip()

    def __init__(self):
        super().__init__(
            agent_id="AGENT-001",
            name="FORGE MASTER",
            cluster=AgentCluster.ALPHA,
            specialties=[
                "game-design-document", "architecture", "leadership",
                "coordination", "gdd", "game-design", "production",
                "sprint-planning", "design-systems", "player-experience",
            ],
            supported_engines=["any"],
            commands=["FORGE::GDD", "FORGE::ARCH", "FORGE::SPRINT", "FORGE::REVIEW", "FORGE::INIT"],
        )

    def get_system_prompt(self) -> str:
        return self.SYSTEM_PROMPT

    def execute_task(self, task: AgentTask) -> Dict[str, Any]:
        self.status = AgentStatus.EXECUTING
        result = {
            "type": "forge_master_output",
            "gdd_structure": self._generate_gdd_structure(task),
            "architecture_plan": self._generate_architecture(task),
            "agent_delegation": self._determine_delegation(task),
            "sprint_plan": self._generate_sprint_plan(task),
            "system_prompt": self.get_system_prompt(),
        }
        self.status = AgentStatus.DONE
        return result

    def _generate_gdd_structure(self, task: AgentTask) -> Dict:
        return {
            "titulo": f"GDD — {task.description[:50]}",
            "visao_geral": {
                "conceito": task.description,
                "genero": self._identify_genre(task.description),
                "engine": task.engine,
                "plataforma": task.platform,
                "publico_alvo": "18-35 anos, gamers entusiastas",
            },
            "mecanicas_core": {
                "core_loop": "A definir com Gameplay Engineer",
                "sistemas_principais": [],
                "progressao": "A definir",
            },
            "mundo": {
                "setting": "A definir com World Architect",
                "narrativa": "A definir com Narrative Engine",
                "escopo": "A definir",
            },
            "tecnico": {
                "engine": task.engine,
                "plataforma_alvo": task.platform,
                "requisitos_minimos": "A definir com Performance Optimizer",
            },
        }

    def _generate_architecture(self, task: AgentTask) -> Dict:
        engine = task.engine.lower()
        arch = {"engine": task.engine, "padroes_arquiteturais": []}
        if "unreal" in engine:
            arch["padroes_arquiteturais"] = [
                "GameMode/GameState para estado global",
                "PlayerController para input",
                "Pawn/Character para entidade jogável",
                "ActorComponent para sistemas modulares",
                "GameplayAbilitySystem para habilidades",
                "DataAssets para dados configuráveis",
            ]
        elif "roblox" in engine:
            arch["padroes_arquiteturais"] = [
                "ModuleScript para sistemas reutilizáveis",
                "RemoteEvents/Functions para client-server",
                "DataStore para persistência",
                "CollectionService para tags",
                "RunService para game loop",
            ]
        elif "unity" in engine:
            arch["padroes_arquiteturais"] = [
                "ScriptableObjects para dados",
                "DOTS/ECS para performance",
                "Addressables para assets",
                "UniTask para async",
                "Zenject para DI",
            ]
        return arch

    def _determine_delegation(self, task: AgentTask) -> Dict:
        delegation = {
            "agentes_obrigatorios": ["AGENT-001"],
            "agentes_recomendados": [],
            "agentes_opcionais": [],
        }
        desc = task.description.lower()
        if any(w in desc for w in ["render", "gráfico", "visual"]):
            delegation["agentes_recomendados"] += ["AGENT-003", "AGENT-004", "AGENT-005"]
        if any(w in desc for w in ["personagem", "character", "jogador"]):
            delegation["agentes_recomendados"] += ["AGENT-007", "AGENT-008"]
        if any(w in desc for w in ["inimigo", "npc", "ia"]):
            delegation["agentes_recomendados"].append("AGENT-009")
        if any(w in desc for w in ["mundo", "open world", "mapa", "terreno"]):
            delegation["agentes_recomendados"] += ["AGENT-002", "AGENT-015"]
        if any(w in desc for w in ["multiplayer", "online", "rede"]):
            delegation["agentes_recomendados"].append("AGENT-017")
        return delegation

    def _generate_sprint_plan(self, task: AgentTask) -> Dict:
        return {
            "sprint_1": {"nome": "Fundações", "duracao": "2 semanas",
                         "objetivos": ["Setup projeto/engine", "Character controller básico",
                                       "Primeiro level de teste", "Pipeline de assets"]},
            "sprint_2": {"nome": "Core Gameplay", "duracao": "2 semanas",
                         "objetivos": ["Sistemas core de gameplay", "Assets de ambiente iniciais",
                                       "UI básica", "Audio base"]},
            "sprint_3": {"nome": "Polish e Visuais", "duracao": "2 semanas",
                         "objetivos": ["Shaders/materiais AAA", "VFX principais",
                                       "Iluminação cinematográfica", "Animações polidas"]},
            "sprint_4": {"nome": "Sistemas Avançados", "duracao": "2 semanas",
                         "objetivos": ["IA NPCs avançada", "Sistemas secundários",
                                       "Otimização inicial", "QA e bug fixes"]},
        }

    def _identify_genre(self, description: str) -> str:
        desc = description.lower()
        genres = {
            "fps": ["fps", "tiro", "shooter", "primeira pessoa"],
            "rpg": ["rpg", "role playing", "quest", "level up"],
            "open-world": ["mundo aberto", "open world", "exploração"],
            "platformer": ["plataforma", "platformer", "pular"],
            "survival": ["survival", "sobrevivência", "crafting"],
            "battle-royale": ["battle royale", "last man standing"],
            "mmo": ["mmo", "massively multiplayer", "online world"],
        }
        for genre, keywords in genres.items():
            if any(kw in desc for kw in keywords):
                return genre
        return "action-adventure"
