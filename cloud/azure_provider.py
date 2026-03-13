"""
Azure Cloud Provider — Stub implementation.

When Azure SDK credentials are configured (AZURE_SUBSCRIPTION_ID, etc.),
this provider connects to Azure Resource Manager for live resource analysis.

Install Azure SDKs: pip install azure-identity azure-mgmt-resource azure-mgmt-compute
"""

from __future__ import annotations

import os
from typing import Optional

from cloud.cloud_provider import CloudProvider


class AzureProvider(CloudProvider):
    provider_name = "azure"

    def __init__(self):
        self.subscription_id = os.getenv("AZURE_SUBSCRIPTION_ID")

    def is_configured(self) -> bool:
        return bool(self.subscription_id)

    def list_resources(self, resource_type: Optional[str] = None) -> list[dict]:
        if not self.is_configured():
            return []
        # TODO: Implement with azure-mgmt-resource when SDK is available
        # from azure.identity import DefaultAzureCredential
        # from azure.mgmt.resource import ResourceManagementClient
        # credential = DefaultAzureCredential()
        # client = ResourceManagementClient(credential, self.subscription_id)
        # resources = client.resources.list()
        return [{"provider": "azure", "status": "stub — configure Azure credentials to enable"}]

    def get_cost_summary(self, days: int = 30) -> dict:
        if not self.is_configured():
            return {"provider": "azure", "status": "not configured"}
        # TODO: Implement with azure-mgmt-costmanagement
        return {"provider": "azure", "total_cost": 0, "currency": "USD", "status": "stub"}

    def get_security_findings(self) -> list[dict]:
        if not self.is_configured():
            return []
        # TODO: Implement with Azure Security Center / Defender
        return []

    def get_metrics_summary(self) -> dict:
        if not self.is_configured():
            return {"provider": "azure", "status": "not configured"}
        # TODO: Implement with Azure Monitor
        return {"provider": "azure", "healthy": 0, "unhealthy": 0, "status": "stub"}
