"""
AI CTO Office — Agent Tests

Tests the agent framework, knowledge system, and engine orchestration.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def test_llm_client_initialization():
    """Test that LLM client initializes in template mode by default."""
    from core.llm_client import LLMClient
    client = LLMClient(provider="template")
    assert client.provider == "template"
    assert client.is_ai_enabled is False


def test_llm_client_template_response():
    """Test template mode generates a structured response."""
    from core.llm_client import LLMClient
    client = LLMClient(provider="template")
    response = client.generate(
        system_prompt="You are a test agent.",
        user_prompt="Analyze this test artifact.",
    )
    assert isinstance(response, str)
    assert len(response) > 0
    assert "template mode" in response.lower()


def test_llm_client_provider_info():
    """Test provider info returns correct structure."""
    from core.llm_client import LLMClient
    client = LLMClient(provider="template")
    info = client.get_provider_info()
    assert "provider" in info
    assert "model" in info
    assert "ai_enabled" in info


def test_models_finding():
    """Test Finding model creation."""
    from core.models import Finding, Severity
    finding = Finding(
        title="Test Finding",
        description="A test finding description",
        severity=Severity.HIGH,
        recommendation="Fix this",
    )
    assert finding.title == "Test Finding"
    assert finding.severity == Severity.HIGH


def test_models_agent_report():
    """Test AgentReport model creation."""
    from core.models import AgentReport
    report = AgentReport(
        agent_name="Test Agent",
        agent_role="Testing",
        summary="Test summary",
    )
    assert report.agent_name == "Test Agent"
    assert len(report.findings) == 0


def test_models_cto_report_markdown():
    """Test CTOReport markdown rendering."""
    from core.models import CTOReport, AgentReport, Finding, Severity
    report = CTOReport(
        target_artifact="test-repo",
        executive_summary="Test summary",
        agent_reports=[
            AgentReport(
                agent_name="🔧 DevOps Agent",
                agent_role="CI/CD",
                summary="Test",
                findings=[
                    Finding(
                        title="No Pipeline",
                        description="Missing CI/CD",
                        severity=Severity.CRITICAL,
                        recommendation="Add pipeline",
                    )
                ],
            )
        ],
    )
    markdown = report.to_markdown()
    assert "# 🏛️" in markdown
    assert "test-repo" in markdown
    assert "DevOps Agent" in markdown


def test_base_agent_creation():
    """Test base agent instantiation."""
    from core.base_agent import BaseAgent
    from core.llm_client import LLMClient

    class TestAgent(BaseAgent):
        name = "Test Agent"
        role = "Testing"
        emoji = "🧪"
        domain = "test"

    agent = TestAgent(llm_client=LLMClient(provider="template"))
    assert agent.name == "Test Agent"
    assert agent.domain == "test"


def test_base_agent_analyze():
    """Test agent analysis produces structured report."""
    from core.base_agent import BaseAgent
    from core.llm_client import LLMClient

    class TestAgent(BaseAgent):
        name = "Test Agent"
        role = "Testing"
        emoji = "🧪"
        domain = "test"

    agent = TestAgent(llm_client=LLMClient(provider="template"))
    report = agent.analyze(artifact_content="test content", artifact_type="test")
    assert report.agent_name == "🧪 Test Agent"
    assert report.agent_role == "Testing"


def test_base_agent_status():
    """Test agent status returns correct structure."""
    from core.base_agent import BaseAgent
    from core.llm_client import LLMClient

    class TestAgent(BaseAgent):
        name = "Test Agent"
        role = "Testing"
        emoji = "🧪"
        domain = "test"

    agent = TestAgent(llm_client=LLMClient(provider="template"))
    status = agent.get_status()
    assert status["name"] == "Test Agent"
    assert status["domain"] == "test"
    assert "knowledge" in status


def test_all_agents_importable():
    """Test that all 9 agents can be imported."""
    from agents import ALL_AGENTS
    assert len(ALL_AGENTS) == 9


def test_all_agents_have_required_attributes():
    """Test all agents have name, role, emoji, domain, and system_prompt."""
    from agents import ALL_AGENTS
    from core.llm_client import LLMClient

    llm = LLMClient(provider="template")
    for agent_cls in ALL_AGENTS:
        agent = agent_cls(llm_client=llm)
        assert agent.name, f"{agent_cls.__name__} missing name"
        assert agent.role, f"{agent_cls.__name__} missing role"
        assert agent.emoji, f"{agent_cls.__name__} missing emoji"
        assert agent.domain, f"{agent_cls.__name__} missing domain"
        assert len(agent.system_prompt) > 50, f"{agent_cls.__name__} system prompt too short"


def test_engine_loads_all_agents():
    """Test engine loads all 9 agents."""
    from core.engine import CTOOfficeEngine
    from core.llm_client import LLMClient

    engine = CTOOfficeEngine(llm_client=LLMClient(provider="template"))
    assert len(engine.agents) == 9


def test_engine_list_agents():
    """Test engine can list agent status."""
    from core.engine import CTOOfficeEngine
    from core.llm_client import LLMClient

    engine = CTOOfficeEngine(llm_client=LLMClient(provider="template"))
    statuses = engine.list_agents()
    assert len(statuses) == 9
    for status in statuses:
        assert "name" in status
        assert "domain" in status


def test_cloud_providers():
    """Test cloud provider stubs are importable and have correct interface."""
    from cloud.azure_provider import AzureProvider
    from cloud.aws_provider import AWSProvider
    from cloud.gcp_provider import GCPProvider

    for ProviderCls in [AzureProvider, AWSProvider, GCPProvider]:
        provider = ProviderCls()
        assert hasattr(provider, "is_configured")
        assert hasattr(provider, "list_resources")
        assert hasattr(provider, "get_cost_summary")
        assert hasattr(provider, "get_security_findings")
        assert hasattr(provider, "get_metrics_summary")
        # Without credentials, should return not-configured
        status = provider.get_status()
        assert "configured" in status
