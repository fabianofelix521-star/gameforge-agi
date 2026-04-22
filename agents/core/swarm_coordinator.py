"""GAME FORGE AGI — Swarm Coordinator. Coordena os 24 agentes."""

from typing import Dict, List
import time
import uuid

from agents.core.agent_base import (
    GameForgeAgent, AgentTask, AgentMessage, AgentStatus, AgentCluster,
)


class SwarmCoordinator:
    VERSION = "1.0.0"
    SYSTEM_NAME = "GAME FORGE AGI"

    def __init__(self):
        self.agents: Dict[str, GameForgeAgent] = {}
        self.active_tasks: Dict[str, AgentTask] = {}
        self.completed_tasks: List[Dict] = []
        self.message_queue: List[AgentMessage] = []
        self._initialized = False
        self._session_id = str(uuid.uuid4())[:8]

    def register_agent(self, agent: GameForgeAgent) -> None:
        self.agents[agent.agent_id] = agent
        print(f"✓ Agente registrado: {agent}")

    def initialize_swarm(self) -> None:
        self._print_banner()
        self._register_all_agents()
        self._initialized = True
        self._print_ready()

    def _print_banner(self) -> None:
        print("""
╔════════════════════════════════════════════════════╗
║         GAME FORGE AGI — SWARM v1.0.0             ║
║      24 AGENTES ESPECIALIZADOS ONLINE             ║
╚════════════════════════════════════════════════════╝
""")

    def _print_ready(self) -> None:
        print(f"\n✅ SWARM INICIALIZADO — {len(self.agents)} agentes ativos")
        print(f"📋 Sessão: {self._session_id}")
        print("\n🎮 PRONTO PARA CRIAR JOGOS AAA")
        print("Use: coordinator.forge_task('Descrição do seu jogo')\n")

    def forge_task(
        self,
        description: str,
        engine: str = "unreal-engine-5",
        platform: str = "pc",
        priority: int = 5,
    ) -> Dict:
        task_id = f"TASK-{str(uuid.uuid4())[:8].upper()}"
        print(f"\n[SWARM] 🚀 Nova tarefa: {task_id}")
        print(f"[SWARM] 📝 {description}")

        relevant = self._analyze_and_route(description, engine)
        print(f"[SWARM] 🤖 Agentes: {[a.name for a in relevant]}")

        task = AgentTask(
            task_id=task_id,
            description=description,
            required_specialties=self._extract_specialties(description),
            engine=engine,
            platform=platform,
            priority=priority,
            context={"description": description},
        )
        self.active_tasks[task_id] = task

        results = self._execute_collaborative(task, relevant)
        final_result = self._aggregate_results(task, results)
        self.completed_tasks.append(final_result)
        return final_result

    def _analyze_and_route(self, description: str, engine: str) -> List[GameForgeAgent]:
        keywords_to_agents = {
            "render": ["AGENT-003"], "shader": ["AGENT-004"], "material": ["AGENT-004"],
            "light": ["AGENT-005"], "iluminação": ["AGENT-005"],
            "vfx": ["AGENT-006"], "efeito": ["AGENT-006"],
            "personagem": ["AGENT-007"], "character": ["AGENT-007"],
            "animação": ["AGENT-008"], "animation": ["AGENT-008"],
            "npc": ["AGENT-009"], "ia": ["AGENT-009"],
            "gameplay": ["AGENT-010"], "combat": ["AGENT-010"], "combate": ["AGENT-010"],
            "física": ["AGENT-012"], "physics": ["AGENT-012"],
            "audio": ["AGENT-013"], "som": ["AGENT-013"],
            "história": ["AGENT-014"], "quest": ["AGENT-014"],
            "terreno": ["AGENT-015"], "terrain": ["AGENT-015"],
            "ambiente": ["AGENT-016"], "environment": ["AGENT-016"],
            "multiplayer": ["AGENT-017"], "rede": ["AGENT-017"],
            "roblox": ["AGENT-018"], "unity": ["AGENT-019"], "godot": ["AGENT-020"],
            "otimização": ["AGENT-021"], "performance": ["AGENT-021"],
            "github": ["AGENT-023"], "pipeline": ["AGENT-023"],
        }
        desc_lower = description.lower()
        selected_ids = {"AGENT-001"}
        for keyword, ids in keywords_to_agents.items():
            if keyword in desc_lower:
                selected_ids.update(ids)
        if len(selected_ids) == 1:
            selected_ids.update(["AGENT-002", "AGENT-010", "AGENT-016"])
        return [self.agents[aid] for aid in selected_ids if aid in self.agents]

    def _extract_specialties(self, description: str) -> List[str]:
        out = []
        for agent in self.agents.values():
            for spec in agent.specialties:
                if spec.lower() in description.lower():
                    out.append(spec)
        return list(set(out)) or ["gameplay", "design"]

    def _execute_collaborative(self, task, agents):
        results = []
        for agent in agents:
            agent.status = AgentStatus.EXECUTING
            print(f"\n[{agent.agent_id} :: {agent.name}] 🔄 Executando...")
            try:
                r = agent.execute_task(task)
                r["agent_id"] = agent.agent_id
                r["agent_name"] = agent.name
                results.append(r)
                agent.status = AgentStatus.DONE
                print(f"[{agent.agent_id} :: {agent.name}] ✅ Concluído")
            except Exception as e:
                agent.status = AgentStatus.ERROR
                print(f"[{agent.agent_id} :: {agent.name}] ❌ Erro: {e}")
        return results

    def _aggregate_results(self, task, results):
        return {
            "task_id": task.task_id,
            "description": task.description,
            "engine": task.engine,
            "platform": task.platform,
            "timestamp": time.time(),
            "agents_used": [r.get("agent_name") for r in results],
            "results": results,
            "summary": f"Tarefa {task.task_id} completada por {len(results)} agentes",
        }

    def _register_all_agents(self) -> None:
        from agents.core.agent_factory import build_all_agents
        for agent in build_all_agents():
            self.register_agent(agent)

    def get_status(self) -> Dict:
        return {
            "system": self.SYSTEM_NAME,
            "version": self.VERSION,
            "session": self._session_id,
            "total_agents": len(self.agents),
            "active_tasks": len(self.active_tasks),
            "completed_tasks": len(self.completed_tasks),
            "agents": [a.get_info() for a in self.agents.values()],
        }

    def list_agents(self) -> None:
        print(f"\n{'='*60}")
        print(f"  GAME FORGE AGI — {len(self.agents)} AGENTES ATIVOS")
        print(f"{'='*60}")
        for cluster in AgentCluster:
            members = [a for a in self.agents.values() if a.cluster == cluster]
            if members:
                print(f"\n  📦 CLUSTER {cluster.value.upper()}:")
                for agent in members:
                    print(f"    {agent}")
        print(f"\n{'='*60}\n")
