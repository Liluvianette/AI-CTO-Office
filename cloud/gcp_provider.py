"""
GCP Cloud Provider — Stub implementation.

When GCP credentials are configured (GOOGLE_APPLICATION_CREDENTIALS, etc.),
this provider connects to GCP APIs for live resource analysis.

Install GCP SDK: pip install google-cloud-resource-manager google-cloud-billing
"""

from __future__ import annotations

import os
from typing import Optional

from cloud.cloud_provider import CloudProvider


class GCPProvider(CloudProvider):
    provider_name = "gcp"

    def __init__(self):
        self.project_id = os.getenv("GCP_PROJECT_ID")
        self.credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

    def is_configured(self) -> bool:
        return bool(self.project_id)

    def list_resources(self, resource_type: Optional[str] = None) -> list[dict]:
        if not self.is_configured():
            return []
        # TODO: Implement with google-cloud-resource-manager
        return [{"provider": "gcp", "status": "stub — configure GCP credentials to enable"}]

    def get_cost_summary(self, days: int = 30) -> dict:
        if not self.is_configured():
            return {"provider": "gcp", "status": "not configured"}
        # TODO: Implement with google-cloud-billing
        return {"provider": "gcp", "total_cost": 0, "currency": "USD", "status": "stub"}

    def get_security_findings(self) -> list[dict]:
        if not self.is_configured():
            return []
        # TODO: Implement with Security Command Center
        return []

    def get_metrics_summary(self) -> dict:
        if not self.is_configured():
            return {"provider": "gcp", "status": "not configured"}
        # TODO: Implement with Cloud Monitoring
        return {"provider": "gcp", "healthy": 0, "unhealthy": 0, "status": "stub"}
