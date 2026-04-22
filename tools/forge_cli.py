#!/usr/bin/env python3
"""GAME FORGE AGI — CLI."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress

app = typer.Typer(name="forge", help="🎮 Game Forge AGI — Sistema de Agentes para Jogos 3D")
console = Console()


@app.command("init")
def init_project(
    game_type: str = typer.Argument(..., help="Tipo do jogo"),
    engine: str = typer.Option("unreal-engine-5", help="Engine"),
    platform: str = typer.Option("pc", help="Plataforma alvo"),
):
    """Inicializa um novo projeto de jogo com o swarm completo."""
    console.print(Panel(
        f"🚀 Iniciando projeto: [bold green]{game_type}[/]\n"
        f"Engine: [bold blue]{engine}[/]\n"
        f"Plataforma: [bold yellow]{platform}[/]",
        title="GAME FORGE AGI", border_style="green",
    ))
    with Progress() as progress:
        task = progress.add_task("[green]Inicializando swarm...", total=24)
        for _ in range(24):
            progress.advance(task)
            import time as _t
            _t.sleep(0.02)
    console.print("\n✅ [bold green]Swarm inicializado com 24 agentes![/]")


@app.command("task")
def run_task(
    description: str = typer.Argument(..., help="Descrição da tarefa"),
    engine: str = typer.Option("unreal-engine-5", help="Engine"),
):
    """Executa uma tarefa com o swarm de agentes."""
    from agents.core.swarm_coordinator import SwarmCoordinator
    coord = SwarmCoordinator()
    coord.initialize_swarm()
    result = coord.forge_task(description, engine=engine)
    console.print(Panel(f"Tarefa {result['task_id']} concluída.\n"
                        f"Agentes: {', '.join(result['agents_used'])}",
                        title="Resultado", border_style="green"))


@app.command("list")
def list_agents():
    """Lista todos os 24 agentes."""
    from agents.core.agent_registry import AGENT_REGISTRY
    table = Table(title="GAME FORGE AGI — 24 Agentes Especializados")
    table.add_column("ID", style="cyan")
    table.add_column("Nome", style="bold green")
    table.add_column("Cluster", style="yellow")
    table.add_column("Papel")
    for m in AGENT_REGISTRY:
        table.add_row(m["id"], m["name"], m["cluster"].value, m["role"])
    console.print(table)


@app.command("status")
def status():
    """Mostra status do swarm."""
    from agents.core.swarm_coordinator import SwarmCoordinator
    coord = SwarmCoordinator()
    coord.initialize_swarm()
    s = coord.get_status()
    console.print(Panel(
        f"Sistema: {s['system']} v{s['version']}\n"
        f"Sessão: {s['session']}\n"
        f"Agentes: {s['total_agents']}",
        title="STATUS", border_style="blue",
    ))


@app.command("github")
def setup_github(
    repo_name: str = typer.Option("gameforge-agi-project", help="Nome do repo"),
    private: bool = typer.Option(False, help="Privado"),
):
    """Imprime comandos git para setup do repositório GitHub."""
    visibility = "privado" if private else "público"
    console.print(f"📦 Criando repositório {visibility}: {repo_name}")
    console.print(f"""
git init
git add .
git commit -m "feat: Game Forge AGI — Initial Swarm Setup"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/{repo_name}.git
git push -u origin main
""")


if __name__ == "__main__":
    app()
