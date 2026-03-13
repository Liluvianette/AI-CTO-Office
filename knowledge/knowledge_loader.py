"""
AI CTO Office — Knowledge Loader

Scans knowledge/sources/ directories, chunks documents,
and ingests them into the vector store for RAG retrieval.

HOW TO TRAIN AGENTS:
  1. Place .md, .yaml, .yml, or .txt files into knowledge/sources/{domain}/
  2. Run: python -m cli.main train
  3. The agent for that domain will now use this knowledge during analysis.

Domains map to agents:
  devops/          → DevOps Agent
  security/        → Security Agent
  architecture/    → Architecture Agent
  platform/        → Platform Engineering Agent
  governance/      → Governance Agent
  observability/   → Observability Agent
  cost_optimization/ → Cost Optimization Agent
  delivery/        → Delivery Intelligence Agent
  ai_strategy/     → AI Strategy Agent
  cloud_azure/     → All agents (Azure-specific context)
  cloud_aws/       → All agents (AWS-specific context)
  cloud_gcp/       → All agents (GCP-specific context)
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.table import Table

from knowledge.memory_store import MemoryStore

console = Console()

# Default knowledge sources directory
DEFAULT_SOURCES_DIR = os.path.join(os.path.dirname(__file__), "sources")

# Map of source directories to agent domains
DOMAIN_MAP = {
    "devops": "devops",
    "security": "security",
    "architecture": "architecture",
    "platform": "platform",
    "governance": "governance",
    "observability": "observability",
    "cost_optimization": "cost_optimization",
    "delivery": "delivery",
    "ai_strategy": "ai_strategy",
    # Cloud-specific knowledge is added to ALL agent domains
    "cloud_azure": "__all__",
    "cloud_aws": "__all__",
    "cloud_gcp": "__all__",
}

# All agent domains
ALL_AGENT_DOMAINS = [
    "devops", "security", "architecture", "platform",
    "governance", "observability", "cost_optimization",
    "delivery", "ai_strategy",
]

# Supported file extensions
SUPPORTED_EXTENSIONS = {".md", ".yaml", ".yml", ".txt", ".json"}


class KnowledgeLoader:
    """
    Loads and ingests knowledge files into the memory store.
    """

    def __init__(
        self,
        memory_store: MemoryStore,
        sources_dir: Optional[str] = None,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
    ):
        self.memory = memory_store
        self.sources_dir = sources_dir or DEFAULT_SOURCES_DIR
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def train_all(self) -> dict[str, int]:
        """
        Ingest all knowledge sources for all domains.

        Returns:
            Dict mapping domain → number of documents ingested.
        """
        console.print("\n[bold cyan]📚 Knowledge Training — Starting Ingestion[/bold cyan]\n")
        results: dict[str, int] = {}

        sources_path = Path(self.sources_dir)
        if not sources_path.exists():
            console.print(f"[yellow]⚠️  Sources directory not found: {self.sources_dir}[/yellow]")
            console.print("   Creating directory structure...")
            self._create_source_directories()
            return results

        for dir_name, target_domain in DOMAIN_MAP.items():
            domain_dir = sources_path / dir_name
            if not domain_dir.exists():
                continue

            files = self._find_files(domain_dir)
            if not files:
                continue

            if target_domain == "__all__":
                # Cloud-specific knowledge goes to all agents
                for agent_domain in ALL_AGENT_DOMAINS:
                    count = self._ingest_files(files, agent_domain, source_tag=dir_name)
                    results[f"{dir_name}→{agent_domain}"] = count
            else:
                count = self._ingest_files(files, target_domain, source_tag=dir_name)
                results[target_domain] = count

        self._print_results(results)
        return results

    def train_domain(self, domain: str) -> int:
        """
        Ingest knowledge for a specific domain only.

        Args:
            domain: The agent domain to train (e.g., 'devops', 'security').

        Returns:
            Number of documents ingested.
        """
        sources_path = Path(self.sources_dir) / domain
        if not sources_path.exists():
            console.print(f"[yellow]⚠️  No sources found for domain: {domain}[/yellow]")
            return 0

        files = self._find_files(sources_path)
        count = self._ingest_files(files, domain, source_tag=domain)
        console.print(f"  ✅ {domain}: {count} documents ingested")
        return count

    def _find_files(self, directory: Path) -> list[Path]:
        """Find all supported files in a directory (recursively)."""
        files = []
        for ext in SUPPORTED_EXTENSIONS:
            files.extend(directory.rglob(f"*{ext}"))
        return sorted(files)

    def _ingest_files(self, files: list[Path], domain: str, source_tag: str = "") -> int:
        """Read, chunk, and ingest files into the memory store."""
        total = 0
        for file_path in files:
            try:
                content = file_path.read_text(encoding="utf-8")
                chunks = self._chunk_text(content)
                metadatas = [
                    {
                        "source_file": str(file_path.name),
                        "source_path": str(file_path),
                        "domain": domain,
                        "source_tag": source_tag,
                        "chunk_index": i,
                    }
                    for i in range(len(chunks))
                ]
                ids = [
                    f"{domain}_{file_path.stem}_{i}"
                    for i in range(len(chunks))
                ]
                count = self.memory.add_documents(
                    domain=domain,
                    documents=chunks,
                    metadatas=metadatas,
                    ids=ids,
                )
                total += count
            except Exception as e:
                console.print(f"  ⚠️  Error reading {file_path.name}: {e}")

        return total

    def _chunk_text(self, text: str) -> list[str]:
        """
        Split text into overlapping chunks for embedding.

        Uses paragraph-aware splitting: tries to break at paragraph
        boundaries, falling back to character-level splitting.
        """
        if len(text) <= self.chunk_size:
            return [text] if text.strip() else []

        chunks: list[str] = []
        # Try paragraph-level splitting first
        paragraphs = text.split("\n\n")
        current_chunk = ""

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            if len(current_chunk) + len(para) + 2 <= self.chunk_size:
                current_chunk += ("\n\n" if current_chunk else "") + para
            else:
                if current_chunk:
                    chunks.append(current_chunk)
                # If a single paragraph exceeds chunk_size, split it
                if len(para) > self.chunk_size:
                    for i in range(0, len(para), self.chunk_size - self.chunk_overlap):
                        chunks.append(para[i : i + self.chunk_size])
                    current_chunk = ""
                else:
                    current_chunk = para

        if current_chunk:
            chunks.append(current_chunk)

        return chunks

    def _create_source_directories(self):
        """Create the knowledge source directory structure."""
        sources_path = Path(self.sources_dir)
        for dir_name in DOMAIN_MAP.keys():
            (sources_path / dir_name).mkdir(parents=True, exist_ok=True)
        console.print(f"  ✅ Created source directories in: {self.sources_dir}")

    def _print_results(self, results: dict[str, int]):
        """Print ingestion results as a table."""
        table = Table(title="Knowledge Ingestion Results")
        table.add_column("Domain", style="cyan")
        table.add_column("Documents", justify="right", style="green")

        for domain, count in sorted(results.items()):
            table.add_row(domain, str(count))

        total = sum(results.values())
        table.add_row("[bold]TOTAL[/bold]", f"[bold]{total}[/bold]")
        console.print(table)

    def get_sources_status(self) -> list[dict]:
        """Return status of knowledge sources."""
        sources_path = Path(self.sources_dir)
        status = []
        for dir_name in DOMAIN_MAP.keys():
            domain_dir = sources_path / dir_name
            if domain_dir.exists():
                files = self._find_files(domain_dir)
                status.append({
                    "domain": dir_name,
                    "files": len(files),
                    "file_names": [f.name for f in files[:5]],
                })
            else:
                status.append({"domain": dir_name, "files": 0, "file_names": []})
        return status
