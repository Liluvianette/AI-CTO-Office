"""
AI CTO Office — Base Agent

Abstract base class for all specialized agents.
Each agent has its own knowledge domain, system prompt, and analysis capabilities.
"""

from __future__ import annotations

from typing import Optional

from core.llm_client import LLMClient
from core.models import AgentReport, Finding, Severity, CloudProvider


class BaseAgent:
    """
    Base class for all AI CTO Office agents.

    Each agent:
      1. Has a specialized role and system prompt
      2. Queries its own knowledge collection for domain context
      3. Analyzes artifacts through its domain lens
      4. Produces structured findings
    """

    # Override in subclasses
    name: str = "Base Agent"
    role: str = "General"
    emoji: str = "🤖"
    domain: str = "general"
    description: str = "Base agent"

    # The system prompt that defines the agent's expertise
    system_prompt: str = (
        "You are a senior engineering advisor specializing in {role}. "
        "Analyze the provided artifact and produce specific, actionable findings."
    )

    def __init__(self, llm_client: LLMClient, memory_store=None):
        """
        Args:
            llm_client: The LLM provider abstraction.
            memory_store: Optional knowledge/memory store for RAG.
        """
        self.llm = llm_client
        self.memory = memory_store
        self._knowledge_count = 0

    def get_system_prompt(self) -> str:
        """Build the full system prompt with role context."""
        return self.system_prompt.format(
            name=self.name,
            role=self.role,
            domain=self.domain,
            description=self.description,
        )

    def retrieve_knowledge(self, query: str, top_k: int = 5) -> list[str]:
        """
        Retrieve relevant knowledge from the agent's memory store.

        Args:
            query: The search query.
            top_k: Number of top results to retrieve.

        Returns:
            List of relevant knowledge chunks.
        """
        if not self.memory:
            return []
        try:
            results = self.memory.query(
                collection_name=self.domain,
                query_text=query,
                n_results=top_k,
            )
            self._knowledge_count = len(results)
            return results
        except Exception:
            return []

    def build_analysis_prompt(
        self,
        artifact_content: str,
        artifact_type: str,
        knowledge_context: list[str],
        cloud_providers: list[str],
    ) -> str:
        """
        Build the full analysis prompt including knowledge context.

        Args:
            artifact_content: The content being analyzed.
            artifact_type: Type of artifact (repo, pipeline, config, etc.).
            knowledge_context: Retrieved knowledge chunks for RAG.
            cloud_providers: Active cloud providers being analyzed.

        Returns:
            Complete prompt string for LLM.
        """
        sections = []

        # Knowledge context
        if knowledge_context:
            sections.append("## Relevant Knowledge Base\n")
            for i, chunk in enumerate(knowledge_context, 1):
                sections.append(f"### Knowledge {i}\n{chunk}\n")

        # Cloud context
        if cloud_providers:
            clouds = ", ".join(c.upper() for c in cloud_providers)
            sections.append(f"## Cloud Providers in Scope: {clouds}\n")

        # Analysis target
        sections.append(f"## Artifact to Analyze ({artifact_type})\n")
        sections.append(artifact_content)

        # Instructions
        sections.append(
            "\n## Instructions\n"
            "Analyze this artifact from your domain perspective.\n"
            "For each finding, provide:\n"
            "1. A clear title\n"
            "2. Description of the issue or observation\n"
            "3. Severity: critical, high, medium, low, or info\n"
            "4. A specific, actionable recommendation\n"
            "5. Which cloud providers are affected (if applicable)\n\n"
            "Format your response as a structured analysis. "
            "Be specific — avoid generic advice. "
            "Reference specific files, configurations, or patterns you observe.\n"
        )

        return "\n".join(sections)

    def analyze(
        self,
        artifact_content: str,
        artifact_type: str = "repository",
        cloud_providers: Optional[list[str]] = None,
    ) -> AgentReport:
        """
        Run the agent's analysis on an artifact.

        Steps:
          1. Retrieve relevant knowledge (RAG)
          2. Build the analysis prompt with knowledge context
          3. Generate analysis via LLM
          4. Parse and return structured report

        Args:
            artifact_content: Content to analyze (file listing, config, etc.).
            artifact_type: What kind of artifact this is.
            cloud_providers: Which cloud providers to consider.

        Returns:
            AgentReport with structured findings.
        """
        providers = cloud_providers or ["azure", "aws", "gcp"]

        # Step 1: Retrieve knowledge (RAG)
        knowledge = self.retrieve_knowledge(
            query=f"{self.role} analysis of {artifact_type}",
            top_k=5,
        )

        # Step 2: Build prompt
        prompt = self.build_analysis_prompt(
            artifact_content=artifact_content,
            artifact_type=artifact_type,
            knowledge_context=knowledge,
            cloud_providers=providers,
        )

        # Step 3: Generate analysis
        system = self.get_system_prompt()
        raw_response = self.llm.generate(
            system_prompt=system,
            user_prompt=prompt,
        )

        # Step 4: Parse into structured report
        report = self._parse_response(raw_response, providers)
        return report

    def _parse_response(
        self, raw_response: str, cloud_providers: list[str]
    ) -> AgentReport:
        """
        Parse the raw LLM response into a structured AgentReport.
        Uses heuristic parsing — LLM output is treated as the summary,
        with finding extraction when structured.
        """
        # For template mode or unstructured responses, wrap as single finding
        findings = []
        if raw_response.strip():
            findings.append(
                Finding(
                    title=f"{self.name} Analysis",
                    description=raw_response[:500] if len(raw_response) > 500 else raw_response,
                    severity=Severity.INFO,
                    category=self.domain,
                    recommendation="See full analysis for details.",
                    cloud_providers=[CloudProvider(c) for c in cloud_providers if c in CloudProvider.__members__.values()],
                )
            )

        return AgentReport(
            agent_name=f"{self.emoji} {self.name}",
            agent_role=self.role,
            findings=findings,
            summary=raw_response,
            knowledge_sources_used=self._knowledge_count,
        )

    def get_status(self) -> dict:
        """Return agent status information."""
        knowledge_status = "not connected"
        if self.memory:
            try:
                count = self.memory.count(self.domain)
                knowledge_status = f"{count} documents"
            except Exception:
                knowledge_status = "empty"

        return {
            "name": self.name,
            "role": self.role,
            "domain": self.domain,
            "emoji": self.emoji,
            "knowledge": knowledge_status,
            "llm_provider": self.llm.provider,
        }
