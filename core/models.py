"""
AI CTO Office — Data Models

Structured models for agent findings, reports, and analysis artifacts.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


# ── Enums ──────────────────────────────────────────────────────────

class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class ActionTimeframe(str, Enum):
    IMMEDIATE = "immediate"
    SHORT_TERM = "short_term"
    LONG_TERM = "long_term"


class CloudProvider(str, Enum):
    AZURE = "azure"
    AWS = "aws"
    GCP = "gcp"
    MULTI = "multi"


# ── Agent Models ───────────────────────────────────────────────────

class Finding(BaseModel):
    """A single finding from an agent's analysis."""
    title: str
    description: str
    severity: Severity = Severity.INFO
    category: str = ""
    recommendation: str = ""
    cloud_providers: list[CloudProvider] = Field(default_factory=list)
    references: list[str] = Field(default_factory=list)


class AgentReport(BaseModel):
    """Report produced by a single agent after analysis."""
    agent_name: str
    agent_role: str
    findings: list[Finding] = Field(default_factory=list)
    summary: str = ""
    knowledge_sources_used: int = 0
    analysis_timestamp: datetime = Field(default_factory=datetime.now)


class SystemicRisk(BaseModel):
    """A cross-agent systemic risk identified during validation."""
    title: str
    description: str
    severity: Severity
    contributing_agents: list[str] = Field(default_factory=list)
    mitigation: str = ""


class RecommendedAction(BaseModel):
    """A strategic recommended action."""
    title: str
    description: str
    timeframe: ActionTimeframe
    responsible_agents: list[str] = Field(default_factory=list)
    priority: int = Field(default=5, ge=1, le=10)


class CTOReport(BaseModel):
    """Full AI CTO Office analysis report."""
    title: str = "AI CTO Office Analysis Report"
    target_artifact: str = ""
    executive_summary: str = ""
    agent_reports: list[AgentReport] = Field(default_factory=list)
    systemic_risks: list[SystemicRisk] = Field(default_factory=list)
    recommended_actions: list[RecommendedAction] = Field(default_factory=list)
    strategic_improvements: str = ""
    generated_at: datetime = Field(default_factory=datetime.now)
    cloud_providers_analyzed: list[CloudProvider] = Field(default_factory=list)

    def to_markdown(self) -> str:
        """Render the report as a structured markdown document."""
        lines: list[str] = []
        lines.append(f"# 🏛️ {self.title}")
        lines.append(f"\n**Target:** `{self.target_artifact}`")
        lines.append(f"**Generated:** {self.generated_at:%Y-%m-%d %H:%M}")
        if self.cloud_providers_analyzed:
            clouds = ", ".join(c.value.upper() for c in self.cloud_providers_analyzed)
            lines.append(f"**Clouds Analyzed:** {clouds}")

        # Executive Summary
        lines.append("\n---\n## 1. Executive Summary\n")
        lines.append(self.executive_summary)

        # Agent Reports
        lines.append("\n---\n## 2. Findings by Agent\n")
        for report in self.agent_reports:
            lines.append(f"### {report.agent_name} ({report.agent_role})\n")
            lines.append(f"_{report.summary}_\n")
            if report.findings:
                lines.append("| # | Finding | Severity | Recommendation |")
                lines.append("|---|---------|----------|----------------|")
                for i, f in enumerate(report.findings, 1):
                    sev = f"{'🔴' if f.severity == Severity.CRITICAL else '🟡' if f.severity == Severity.HIGH else '🔵' if f.severity == Severity.MEDIUM else '⚪'} {f.severity.value}"
                    lines.append(f"| {i} | **{f.title}**: {f.description} | {sev} | {f.recommendation} |")
            lines.append("")

        # Systemic Risks
        if self.systemic_risks:
            lines.append("\n---\n## 3. Systemic Risks\n")
            lines.append("| # | Risk | Severity | Agents | Mitigation |")
            lines.append("|---|------|----------|--------|------------|")
            for i, risk in enumerate(self.systemic_risks, 1):
                agents = ", ".join(risk.contributing_agents)
                lines.append(f"| {i} | **{risk.title}**: {risk.description} | {risk.severity.value} | {agents} | {risk.mitigation} |")

        # Recommended Actions
        if self.recommended_actions:
            lines.append("\n---\n## 4. Recommended Actions\n")
            for timeframe in ActionTimeframe:
                actions = [a for a in self.recommended_actions if a.timeframe == timeframe]
                if actions:
                    label = timeframe.value.replace("_", " ").title()
                    lines.append(f"### {label}\n")
                    for a in sorted(actions, key=lambda x: x.priority):
                        lines.append(f"- **{a.title}** (P{a.priority}): {a.description}")
                    lines.append("")

        # Strategic Improvements
        if self.strategic_improvements:
            lines.append("\n---\n## 5. Strategic Improvements\n")
            lines.append(self.strategic_improvements)

        return "\n".join(lines)
