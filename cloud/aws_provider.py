"""
AWS Cloud Provider — Stub implementation.

When AWS credentials are configured (AWS_ACCESS_KEY_ID, etc.),
this provider connects to AWS APIs for live resource analysis.

Install AWS SDK: pip install boto3
"""

from __future__ import annotations

import os
from typing import Optional

from cloud.cloud_provider import CloudProvider


class AWSProvider(CloudProvider):
    provider_name = "aws"

    def __init__(self):
        self.access_key = os.getenv("AWS_ACCESS_KEY_ID")
        self.region = os.getenv("AWS_REGION", "us-east-1")

    def is_configured(self) -> bool:
        return bool(self.access_key)

    def list_resources(self, resource_type: Optional[str] = None) -> list[dict]:
        if not self.is_configured():
            return []
        # TODO: Implement with boto3
        # import boto3
        # client = boto3.client('resourcegroupstaggingapi', region_name=self.region)
        # resources = client.get_resources()
        return [{"provider": "aws", "status": "stub — configure AWS credentials to enable"}]

    def get_cost_summary(self, days: int = 30) -> dict:
        if not self.is_configured():
            return {"provider": "aws", "status": "not configured"}
        # TODO: Implement with boto3 Cost Explorer
        return {"provider": "aws", "total_cost": 0, "currency": "USD", "status": "stub"}

    def get_security_findings(self) -> list[dict]:
        if not self.is_configured():
            return []
        # TODO: Implement with AWS Security Hub
        return []

    def get_metrics_summary(self) -> dict:
        if not self.is_configured():
            return {"provider": "aws", "status": "not configured"}
        # TODO: Implement with CloudWatch
        return {"provider": "aws", "healthy": 0, "unhealthy": 0, "status": "stub"}
