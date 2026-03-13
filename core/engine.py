"""
AI CTO Office — Multi-Agent Orchestration Engine

Coordinates the 9 specialized agents through the 3-step analysis process:
  1. Independent Analysis — each agent analyzes in parallel
  2. Cross-Agent Validation — agents identify cross-domain risks
  3. Strategic Synthesis — produces the unified CTO report
"""

from __future__ import annotations

from typing import Optional

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from core.llm_client import LLMClient
from core.models import (
    CTOReport,
    AgentReport,
    SystemicRisk,
    RecommendedAction,
    Severity,
    ActionTimeframe,
    CloudProvider,
)

console = Console()


class CTOOfficeEngine:
    """
    The central orchestration engine for the AI CTO Office.

    Usage:
        engine = CTOOfficeEngine()
        report = engine.analyze(artifact_content, artifact_type="repository")
        print(report.to_markdown())
    """

    def __init__(
        self,
        llm_client: Optional[LLMClient] = None,
        memory_store=None,
        cloud_providers: Optional[list[str]] = None,
    ):
        self.llm = llm_client or LLMClient()
        self.memory = memory_store
        self.cloud_providers = cloud_providers or ["azure", "aws", "gcp"]
        self.agents: list = []
        self._load_agents()

    def _load_agents(self):
        """Load all 9 specialized agents."""
        from agents.devops_agent import DevOpsAgent
        from agents.architecture_agent import ArchitectureAgent
        from agents.security_agent import SecurityAgent
        from agents.platform_agent import PlatformAgent
        from agents.governance_agent import GovernanceAgent
        from agents.observability_agent import ObservabilityAgent
        from agents.cost_agent import CostAgent
        from agents.delivery_agent import DeliveryAgent
        from agents.ai_strategy_agent import AIStrategyAgent

        agent_classes = [
            DevOpsAgent,
            ArchitectureAgent,
            SecurityAgent,
            PlatformAgent,
            GovernanceAgent,
            ObservabilityAgent,
            CostAgent,
            DeliveryAgent,
            AIStrategyAgent,
        ]

        self.agents = [
            cls(llm_client=self.llm, memory_store=self.memory)
            for cls in agent_classes
        ]

    def analyze(
        self,
        artifact_content: str,
        artifact_type: str = "repository",
        target_name: str = "unknown",
    ) -> CTOReport:
        """
        Run the full 3-step AI CTO Office analysis.

        Args:
            artifact_content: The content to analyze.
            artifact_type: Type of artifact (repository, pipeline, config, etc.).
            target_name: Name of the target being analyzed.

        Returns:
            Complete CTOReport with all agent findings.
        """
        console.print("\n[bold cyan]🏛️  AI CTO Office — Analysis Starting[/bold cyan]\n")
        console.print(f"  📎 Target: [bold]{target_name}[/bold]")
        console.print(f"  📦 Type: {artifact_type}")
        console.print(f"  ☁️  Clouds: {', '.join(c.upper() for c in self.cloud_providers)}")
        console.print(f"  🤖 LLM: {self.llm.provider} ({'AI-powered' if self.llm.is_ai_enabled else 'template mode'})")
        console.print()

        # ── Step 1: Independent Analysis ──────────────────────────
        agent_reports = self._step1_independent_analysis(artifact_content, artifact_type)

        # ── Step 2: Cross-Agent Validation ────────────────────────
        systemic_risks = self._step2_cross_validation(agent_reports)

        # ── Step 3: Strategic Synthesis ───────────────────────────
        report = self._step3_synthesis(
            agent_reports=agent_reports,
            systemic_risks=systemic_risks,
            target_name=target_name,
        )

        console.print("\n[bold green]✅ Analysis Complete[/bold green]\n")
        return report

    def _step1_independent_analysis(
        self, artifact_content: str, artifact_type: str
    ) -> list[AgentReport]:
        """Step 1: Each agent analyzes independently."""
        console.print("[bold]Step 1/3 — Independent Agent Analysis[/bold]")
        reports: list[AgentReport] = []

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            for agent in self.agents:
                task = progress.add_task(
                    f"  {agent.emoji} {agent.name} analyzing...", total=None
                )
                try:
                    report = agent.analyze(
                        artifact_content=artifact_content,
                        artifact_type=artifact_type,
                        cloud_providers=self.cloud_providers,
                    )
                    reports.append(report)
                    progress.update(
                        task,
                        description=f"  {agent.emoji} {agent.name} — {len(report.findings)} findings",
                        completed=True,
                    )
                except Exception as e:
                    console.print(f"  ⚠️  {agent.name} failed: {e}")
                    reports.append(
                        AgentReport(
                            agent_name=f"{agent.emoji} {agent.name}",
                            agent_role=agent.role,
                            summary=f"Analysis failed: {e}",
                        )
                    )

        console.print(f"  📊 Total: {sum(len(r.findings) for r in reports)} findings from {len(reports)} agents\n")
        return reports

    def _step2_cross_validation(
        self, agent_reports: list[AgentReport]
    ) -> list[SystemicRisk]:
        """
        Step 2: Cross-agent validation to identify systemic risks.
        Uses heuristic pattern matching across agent findings.
        """
        console.print("[bold]Step 2/3 — Cross-Agent Validation[/bold]")
        risks: list[SystemicRisk] = []

        # Heuristic: Check for common cross-cutting concerns
        all_findings_text = " ".join(
            f.description for r in agent_reports for f in r.findings
        ).lower()

        # Pattern: Security + DevOps conflict (secrets in pipelines)
        if "secret" in all_findings_text and "pipeline" in all_findings_text:
            risks.append(
                SystemicRisk(
                    title="Secrets Management in CI/CD",
                    description="Multiple agents flagged potential secrets exposure in deployment pipelines.",
                    severity=Severity.HIGH,
                    contributing_agents=["Security Agent", "DevOps Agent"],
                    mitigation="Implement centralized secrets management (Vault, AWS Secrets Manager, Azure Key Vault) with pipeline integration.",
                )
            )

        # Pattern: Cost + Architecture misalignment
        if "cost" in all_findings_text and ("scale" in all_findings_text or "resource" in all_findings_text):
            risks.append(
                SystemicRisk(
                    title="Cost-Architecture Misalignment",
                    description="Architecture decisions may have cost implications not fully analyzed.",
                    severity=Severity.MEDIUM,
                    contributing_agents=["Cost Optimization Agent", "Architecture Agent"],
                    mitigation="Establish FinOps review gate for all architecture decisions involving new cloud resources.",
                )
            )

        # Pattern: Observability gaps
        if "monitor" in all_findings_text or "observ" in all_findings_text:
            if "log" not in all_findings_text or "metric" not in all_findings_text:
                risks.append(
                    SystemicRisk(
                        title="Incomplete Observability Coverage",
                        description="Monitoring strategy may not cover all three pillars (logs, metrics, traces).",
                        severity=Severity.MEDIUM,
                        contributing_agents=["Observability Agent", "Platform Engineering Agent"],
                        mitigation="Implement OpenTelemetry-based observability covering all three pillars.",
                    )
                )

        if self.llm.is_ai_enabled and agent_reports:
            # Use LLM for deeper cross-validation
            summaries = "\n\n".join(
                f"**{r.agent_name}**: {r.summary[:300]}" for r in agent_reports
            )
            cross_prompt = (
                f"Given these agent analysis summaries, identify 2-3 systemic risks "
                f"that span multiple domains:\n\n{summaries}\n\n"
                f"For each risk, state: title, description, severity, contributing agents, and mitigation."
            )
            raw = self.llm.generate(
                system_prompt="You are a CTO synthesizing cross-domain risks.",
                user_prompt=cross_prompt,
            )
            # Add the raw cross-validation as a general risk
            if raw.strip():
                risks.append(
                    SystemicRisk(
                        title="AI Cross-Validation Insights",
                        description=raw[:500],
                        severity=Severity.MEDIUM,
                        contributing_agents=["All Agents"],
                        mitigation="See detailed cross-validation analysis.",
                    )
                )

        console.print(f"  🔍 Identified {len(risks)} systemic risks\n")
        return risks

    def _step3_synthesis(
        self,
        agent_reports: list[AgentReport],
        systemic_risks: list[SystemicRisk],
        target_name: str,
    ) -> CTOReport:
        """Step 3: Synthesize all findings into the executive report."""
        console.print("[bold]Step 3/3 — Strategic Synthesis[/bold]")

        # Build executive summary
        total_findings = sum(len(r.findings) for r in agent_reports)
        critical_count = sum(
            1 for r in agent_reports for f in r.findings if f.severity == Severity.CRITICAL
        )
        high_count = sum(
            1 for r in agent_reports for f in r.findings if f.severity == Severity.HIGH
        )

        executive_summary = (
            f"The AI CTO Office analyzed **{target_name}** with {len(self.agents)} specialized agents. "
            f"The analysis produced **{total_findings} findings** "
            f"({critical_count} critical, {high_count} high priority) "
            f"and **{len(systemic_risks)} systemic risks**.\n\n"
        )

        if self.llm.is_ai_enabled:
            summaries = "\n".join(f"- {r.agent_name}: {r.summary[:200]}" for r in agent_reports)
            synth_prompt = (
                f"Write a 2-3 paragraph executive summary for a CTO audience:\n\n"
                f"Target: {target_name}\n"
                f"Agent summaries:\n{summaries}\n"
                f"Systemic risks: {len(systemic_risks)}\n"
                f"Total findings: {total_findings} (critical: {critical_count}, high: {high_count})"
            )
            ai_summary = self.llm.generate(
                system_prompt="You are a CTO writing an executive summary.",
                user_prompt=synth_prompt,
            )
            executive_summary += ai_summary

        # Build recommended actions from findings
        actions = self._extract_actions(agent_reports)

        report = CTOReport(
            title="AI CTO Office Analysis Report",
            target_artifact=target_name,
            executive_summary=executive_summary,
            agent_reports=agent_reports,
            systemic_risks=systemic_risks,
            recommended_actions=actions,
            strategic_improvements=self._build_strategic_improvements(agent_reports),
            cloud_providers_analyzed=[
                CloudProvider(c) for c in self.cloud_providers
                if c in [e.value for e in CloudProvider]
            ],
        )

        console.print(f"  📝 Report generated: {total_findings} findings, {len(actions)} actions\n")
        return report

    def _extract_actions(self, reports: list[AgentReport]) -> list[RecommendedAction]:
        """Extract recommended actions from agent findings."""
        actions: list[RecommendedAction] = []
        for report in reports:
            for finding in report.findings:
                if finding.recommendation:
                    # Map severity to timeframe
                    if finding.severity in (Severity.CRITICAL,):
                        timeframe = ActionTimeframe.IMMEDIATE
                        priority = 1
                    elif finding.severity in (Severity.HIGH,):
                        timeframe = ActionTimeframe.SHORT_TERM
                        priority = 3
                    else:
                        timeframe = ActionTimeframe.LONG_TERM
                        priority = 5

                    actions.append(
                        RecommendedAction(
                            title=finding.title,
                            description=finding.recommendation,
                            timeframe=timeframe,
                            responsible_agents=[report.agent_name],
                            priority=priority,
                        )
                    )
        return actions

    def _build_strategic_improvements(self, reports: list[AgentReport]) -> str:
        """Build strategic improvements section."""
        lines = [
            "| Area | Agent | Key Insight |",
            "|------|-------|-------------|",
        ]
        for report in reports:
            summary_preview = report.summary[:100].replace("\n", " ") if report.summary else "N/A"
            lines.append(f"| {report.agent_role} | {report.agent_name} | {summary_preview} |")
        return "\n".join(lines)

    def list_agents(self) -> list[dict]:
        """Return status information for all agents."""
        return [agent.get_status() for agent in self.agents]
