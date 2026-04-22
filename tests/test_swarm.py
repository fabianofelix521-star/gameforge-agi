"""Smoke test do swarm: registra os 24 agentes e roda uma tarefa."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.core.swarm_coordinator import SwarmCoordinator
from agents.core.agent_registry import AGENT_REGISTRY


def test_registry_has_24_agents():
    assert len(AGENT_REGISTRY) == 24


def test_swarm_initializes():
    coord = SwarmCoordinator()
    coord.initialize_swarm()
    assert len(coord.agents) == 24


def test_forge_task_runs():
    coord = SwarmCoordinator()
    coord.initialize_swarm()
    result = coord.forge_task("Criar combat system com personagem", engine="unreal-engine-5")
    assert result["task_id"].startswith("TASK-")
    assert len(result["agents_used"]) >= 1


if __name__ == "__main__":
    test_registry_has_24_agents()
    test_swarm_initializes()
    test_forge_task_runs()
    print("\n✅ TODOS OS TESTES PASSARAM")
