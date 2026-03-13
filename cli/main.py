"""
AI CTO Office — CLI Entry Point

Commands:
  analyze <path>               Run full CTO Office analysis on a repo/artifact
  train [--agent <domain>]     Ingest knowledge sources into vector store
  agents list                  Show all agents and their status
  agents ask <agent> <question> Query a single agent
  status                       Show system status (LLM, memory, clouds)
  report <path> --output <file> Generate and save analysis report
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.llm_client import LLMClient
from core.engine import CTOOfficeEngine
from knowledge.embedding_client import EmbeddingClient
from knowledge.memory_store import MemoryStore
from knowledge.knowledge_loader import KnowledgeLoader

console = Console()
app = typer.Typer(
    name="cto-office",
    help="🏛️ AI CTO Office — Multi-Agent Engineering Advisory System",
    add_completion=False,
)
agents_app = typer.Typer(help="Agent management commands")
app.add_typer(agents_app, name="agents")


def _build_engine() -> tuple[CTOOfficeEngine, MemoryStore]:
    """Build the engine with all dependencies."""
    embedding_client = EmbeddingClient()
    memory_store = MemoryStore(embedding_client=embedding_client)
    llm_client = LLMClient()
    engine = CTOOfficeEngine(
        llm_client=llm_client,
        memory_store=memory_store,
    )
    return engine, memory_store


@app.command()
def analyze(
    path: str = typer.Argument(".", help="Path to repository or artifact to analyze"),
    output: Optional[str] = typer.Option(None, "--output", "-o", help="Save report to file"),
):
    """🔍 Run full AI CTO Office analysis on a repository or artifact."""
    target_path = Path(path).resolve()
    if not target_path.exists():
        console.print(f"[red]❌ Path not found: {target_path}[/red]")
        raise typer.Exit(1)

    # Collect artifact content
    artifact_content = _collect_artifact(target_path)
    artifact_type = "repository" if target_path.is_dir() else "file"

    engine, _ = _build_engine()
    report = engine.analyze(
        artifact_content=artifact_content,
        artifact_type=artifact_type,
        target_name=str(target_path.name),
    )

    # Render report
    markdown = report.to_markdown()
    console.print(Panel(markdown, title="📄 Analysis Report", border_style="cyan"))

    # Save if requested
    if output:
        output_path = Path(output)
        output_path.write_text(markdown, encoding="utf-8")
        console.print(f"\n💾 Report saved to: {output_path}")


@app.command()
def train(
    agent: Optional[str] = typer.Option(None, "--agent", "-a", help="Train specific agent domain"),
    clear: bool = typer.Option(False, "--clear", help="Clear existing knowledge before training"),
):
    """📚 Ingest knowledge sources into the vector store."""
    embedding_client = EmbeddingClient()
    memory_store = MemoryStore(embedding_client=embedding_client)
    loader = KnowledgeLoader(memory_store=memory_store)

    if clear:
        console.print("[yellow]🗑️ Clearing existing knowledge...[/yellow]")
        memory_store.clear(agent)

    if agent:
        console.print(f"[cyan]📚 Training agent: {agent}[/cyan]")
        count = loader.train_domain(agent)
        console.print(f"✅ Ingested {count} documents for {agent}")
    else:
        console.print("[cyan]📚 Training all agents...[/cyan]")
        loader.train_all()


@agents_app.command("list")
def agents_list():
    """📋 Show all agents and their status."""
    engine, _ = _build_engine()
    agents_status = engine.list_agents()

    table = Table(title="🏛️ AI CTO Office — Agent Registry")
    table.add_column("Emoji", justify="center")
    table.add_column("Agent", style="cyan")
    table.add_column("Role", style="white")
    table.add_column("Domain", style="magenta")
    table.add_column("Knowledge", style="green")
    table.add_column("LLM", style="yellow")

    for agent in agents_status:
        table.add_row(
            agent["emoji"],
            agent["name"],
            agent["role"],
            agent["domain"],
            agent["knowledge"],
            agent["llm_provider"],
        )

    console.print(table)


@agents_app.command("ask")
def agents_ask(
    domain: str = typer.Argument(help="Agent domain (devops, security, architecture, etc.)"),
    question: str = typer.Argument(help="Question to ask the agent"),
):
    """❓ Ask a specific agent a question."""
    engine, _ = _build_engine()

    # Find the agent by domain
    target_agent = None
    for agent in engine.agents:
        if agent.domain == domain:
            target_agent = agent
            break

    if not target_agent:
        console.print(f"[red]❌ Agent not found for domain: {domain}[/red]")
        console.print("Available domains: " + ", ".join(a.domain for a in engine.agents))
        raise typer.Exit(1)

    console.print(f"\n{target_agent.emoji} [bold]{target_agent.name}[/bold] analyzing...\n")

    report = target_agent.analyze(
        artifact_content=question,
        artifact_type="question",
    )

    console.print(Panel(report.summary, title=f"{target_agent.emoji} {target_agent.name}", border_style="cyan"))


@app.command()
def status():
    """📊 Show system status (LLM, memory, cloud providers)."""
    engine, memory_store = _build_engine()

    # LLM Status
    llm_info = engine.llm.get_provider_info()
    console.print(Panel(
        f"Provider: [bold]{llm_info['provider']}[/bold]\n"
        f"Model: {llm_info['model']}\n"
        f"AI Enabled: {'✅ Yes' if llm_info['ai_enabled'] else '❌ No (template mode)'}",
        title="🤖 LLM Status",
        border_style="cyan",
    ))

    # Memory Status
    mem_status = memory_store.get_status()
    mem_details = "\n".join(
        f"  {d['name']}: {d['count']} docs" for d in mem_status.get("details", [])
    ) or "  No collections yet"
    console.print(Panel(
        f"Backend: {mem_status['backend']}\n"
        f"Collections: {mem_status['collections']}\n"
        f"Total Documents: {mem_status['total_documents']}\n"
        f"Ready: {'✅' if mem_status['ready'] else '❌'}\n\n"
        f"Collections:\n{mem_details}",
        title="📚 Knowledge Store",
        border_style="green",
    ))

    # Cloud Providers
    from cloud.azure_provider import AzureProvider
    from cloud.aws_provider import AWSProvider
    from cloud.gcp_provider import GCPProvider

    providers = [AzureProvider(), AWSProvider(), GCPProvider()]
    cloud_lines = "\n".join(
        f"  {'✅' if p.is_configured() else '⬜'} {p.provider_name.upper()}: "
        f"{'configured' if p.is_configured() else 'not configured'}"
        for p in providers
    )
    console.print(Panel(cloud_lines, title="☁️ Cloud Providers", border_style="yellow"))

    # Agents
    console.print()
    agents_list()


def _collect_artifact(path: Path) -> str:
    """Collect content from a path for analysis."""
    if path.is_file():
        try:
            return path.read_text(encoding="utf-8")
        except Exception:
            return f"[Binary file: {path.name}]"

    # For directories, collect file listing and key files
    lines: list[str] = []
    lines.append(f"# Repository: {path.name}\n")
    lines.append("## File Structure\n```")

    file_count = 0
    for item in sorted(path.rglob("*")):
        if any(skip in str(item) for skip in [
            "__pycache__", ".git", "node_modules", "venv", ".venv",
            "chroma_data", ".egg-info", "dist", "build",
        ]):
            continue
        rel = item.relative_to(path)
        if item.is_file():
            size = item.stat().st_size
            lines.append(f"  {rel} ({size} bytes)")
            file_count += 1
        else:
            lines.append(f"  {rel}/")
    lines.append("```\n")
    lines.append(f"Total files: {file_count}\n")

    # Read key configuration files
    key_files = [
        "README.md", "requirements.txt", "package.json", "Dockerfile",
        "docker-compose.yml", "docker-compose.yaml",
        ".github/workflows/*.yml", ".github/workflows/*.yaml",
        "terraform/*.tf", "Makefile", "pyproject.toml",
        ".env.example", "setup.py", "setup.cfg",
    ]
    for pattern in key_files:
        for match in path.glob(pattern):
            try:
                content = match.read_text(encoding="utf-8")
                rel = match.relative_to(path)
                lines.append(f"\n## {rel}\n```\n{content[:2000]}\n```\n")
            except Exception:
                continue

    return "\n".join(lines)


@app.command()
def report(
    path: str = typer.Argument(".", help="Path to analyze"),
    output: str = typer.Option("cto_report.md", "--output", "-o", help="Output file"),
):
    """📝 Generate and save a full CTO Office analysis report."""
    analyze(path=path, output=output)


if __name__ == "__main__":
    app()
