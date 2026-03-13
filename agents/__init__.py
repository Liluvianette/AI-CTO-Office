"""
AI CTO Office — Agents Package
"""

from agents.devops_agent import DevOpsAgent
from agents.architecture_agent import ArchitectureAgent
from agents.security_agent import SecurityAgent
from agents.platform_agent import PlatformAgent
from agents.governance_agent import GovernanceAgent
from agents.observability_agent import ObservabilityAgent
from agents.cost_agent import CostAgent
from agents.delivery_agent import DeliveryAgent
from agents.ai_strategy_agent import AIStrategyAgent

ALL_AGENTS = [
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
