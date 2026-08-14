import json
import os
from dataclasses import dataclass
from typing import Any, Optional
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class LokiConfig:
    base_url: str = "http://localhost:3100"
    timeout_seconds: float = 10.0

    @classmethod
    def from_env(cls) -> "LokiConfig":
        return cls(
            base_url=os.getenv("LOKI_BASE_URL", cls.base_url),
            timeout_seconds=float(os.getenv("LOKI_TIMEOUT_SECONDS", "10")),
        )


class LokiError(RuntimeError):
    """Raised when a Loki query cannot be completed."""


class LokiClient:
    def __init__(self, config: Optional[LokiConfig] = None) -> None:
        self.config = config or LokiConfig.from_env()

    def query_range(self, logql: str, *, limit: int = 100) -> dict[str, Any]:
        if not logql.strip():
            raise ValueError("A consulta LogQL nao pode ser vazia.")
        if len(logql) > 4096:
            raise ValueError("A consulta LogQL excede o limite de tamanho.")
        if not 1 <= limit <= 1000:
            raise ValueError("O limite de logs deve estar entre 1 e 1000.")

        params = {"query": logql, "limit": str(limit), "direction": "backward"}
        url = f"{self.config.base_url.rstrip('/')}/loki/api/v1/query_range?{urlencode(params)}"
        request = Request(url, headers={"Accept": "application/json"}, method="GET")
        try:
            with urlopen(request, timeout=self.config.timeout_seconds) as response:
                result = json.load(response)
        except (HTTPError, URLError, TimeoutError, OSError) as error:
            raise LokiError(f"Falha ao consultar Loki: {error}") from error

        if result.get("status") != "success":
            raise LokiError("Loki retornou uma resposta sem status success.")
        data = result.get("data")
        if not isinstance(data, dict):
            raise LokiError("Resposta do Loki nao possui dados estruturados.")
        return data
