"""
AI CTO Office — Abstract Cloud Provider Interface

Defines the common interface for all cloud providers.
Implementations: azure_provider.py, aws_provider.py, gcp_provider.py
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional


class CloudProvider(ABC):
    """
    Abstract interface for cloud provider integrations.

    All cloud providers must implement these methods.
    When credentials are not configured, methods return empty results gracefully.
    """

    provider_name: str = "unknown"

    @abstractmethod
    def is_configured(self) -> bool:
        """Check if the provider credentials are configured."""
        ...

    @abstractmethod
    def list_resources(self, resource_type: Optional[str] = None) -> list[dict]:
        """
        List cloud resources.

        Args:
            resource_type: Optional filter (e.g., 'vm', 'storage', 'network').

        Returns:
            List of resource dicts with at minimum: name, type, region, tags.
        """
        ...

    @abstractmethod
    def get_cost_summary(self, days: int = 30) -> dict:
        """
        Get cost summary for the specified period.

        Args:
            days: Number of days to look back.

        Returns:
            Dict with: total_cost, currency, top_services, daily_average.
        """
        ...

    @abstractmethod
    def get_security_findings(self) -> list[dict]:
        """
        Get security findings/recommendations from the cloud provider.

        Returns:
            List of dicts with: title, severity, resource, recommendation.
        """
        ...

    @abstractmethod
    def get_metrics_summary(self) -> dict:
        """
        Get a summary of resource health/metrics.

        Returns:
            Dict with key metrics: healthy_resources, unhealthy_resources, alerts.
        """
        ...

    def get_status(self) -> dict:
        """Return provider connection status."""
        return {
            "provider": self.provider_name,
            "configured": self.is_configured(),
        }
