import json
import os
from dataclasses import dataclass
from typing import Any, Optional
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class PrometheusConfig:
    base_url: str = "http://localhost:9090"
    timeout_seconds: float = 10.0

    @classmethod
    def from_env(cls) -> "PrometheusConfig":
        return cls(
            base_url=os.getenv("PROMETHEUS_BASE_URL", cls.base_url),
            timeout_seconds=float(os.getenv("PROMETHEUS_TIMEOUT_SECONDS", "10")),
        )


class PrometheusError(RuntimeError):
    """Raised when a Prometheus query cannot be completed."""


class PrometheusClient:
    def __init__(self, config: Optional[PrometheusConfig] = None) -> None:
        self.config = config or PrometheusConfig.from_env()

    def query(self, promql: str) -> dict[str, Any]:
        if not promql.strip():
            raise ValueError("A consulta PromQL nao pode ser vazia.")
        if len(promql) > 4096:
            raise ValueError("A consulta PromQL excede o limite de tamanho.")

        url = f"{self.config.base_url.rstrip('/')}/api/v1/query?{urlencode({'query': promql})}"
        request = Request(url, headers={"Accept": "application/json"}, method="GET")
        try:
            with urlopen(request, timeout=self.config.timeout_seconds) as response:
                result = json.load(response)
        except (HTTPError, URLError, TimeoutError, OSError) as error:
            raise PrometheusError(f"Falha ao consultar Prometheus: {error}") from error

        if result.get("status") != "success":
            raise PrometheusError("Prometheus retornou uma resposta sem status success.")
        data = result.get("data")
        if not isinstance(data, dict):
            raise PrometheusError("Resposta do Prometheus nao possui dados estruturados.")
        return data
