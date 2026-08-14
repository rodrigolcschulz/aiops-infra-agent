import json
import os
from dataclasses import dataclass
from typing import Any, Optional
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class JaegerConfig:
    base_url: str = "http://localhost:16686"
    timeout_seconds: float = 10.0

    @classmethod
    def from_env(cls) -> "JaegerConfig":
        return cls(
            base_url=os.getenv("JAEGER_BASE_URL", cls.base_url),
            timeout_seconds=float(os.getenv("JAEGER_TIMEOUT_SECONDS", "10")),
        )


class JaegerError(RuntimeError):
    """Raised when a Jaeger query cannot be completed."""


class JaegerClient:
    def __init__(self, config: Optional[JaegerConfig] = None) -> None:
        self.config = config or JaegerConfig.from_env()

    def traces(self, service: str, *, lookback: str = "1h", limit: int = 20) -> dict[str, Any]:
        if not service.strip():
            raise ValueError("O nome do servico nao pode ser vazio.")
        if len(service) > 255:
            raise ValueError("O nome do servico excede o limite de tamanho.")
        if not 1 <= limit <= 100:
            raise ValueError("O limite de traces deve estar entre 1 e 100.")

        params = {"service": service, "lookback": lookback, "limit": str(limit)}
        url = f"{self.config.base_url.rstrip('/')}/api/traces?{urlencode(params)}"
        request = Request(url, headers={"Accept": "application/json"}, method="GET")
        try:
            with urlopen(request, timeout=self.config.timeout_seconds) as response:
                result = json.load(response)
        except (HTTPError, URLError, TimeoutError, OSError) as error:
            raise JaegerError(f"Falha ao consultar Jaeger: {error}") from error

        data = result.get("data")
        if not isinstance(data, list):
            raise JaegerError("Resposta do Jaeger nao possui a lista 'data'.")
        return result
