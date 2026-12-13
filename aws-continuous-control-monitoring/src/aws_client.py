
"""Reusable AWS service clients for control evaluation."""

import boto3

from botocore.config import Config as BotoConfig
from botocore.client import BaseClient


class AWSClients:
    def __init__(self, region: str):
        self.region = region
        self.session = boto3.Session(region_name=region)
        self._clients: dict[str, BaseClient] = {}

        self.client_config = BotoConfig(
            retries={
                "mode": "standard",
                "total_max_attempts": 3,
            },
            connect_timeout=5,
            read_timeout=15,
        )

    def get(self, service: str) -> BaseClient:
        if service not in self._clients:
            self._clients[service] = self.session.client(
                service,
                config=self.client_config,
            )

        return self._clients[service]

    def identity(self) -> dict:
        return self.get("sts").get_caller_identity()
