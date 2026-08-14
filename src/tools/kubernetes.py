import json
import subprocess
from collections.abc import Callable
from typing import Any, Optional


CommandRunner = Callable[..., subprocess.CompletedProcess[str]]


class KubernetesToolError(RuntimeError):
    """Raised when a read-only Kubernetes inspection fails."""


class KubernetesReadOnlyClient:
    def __init__(self, runner: Optional[CommandRunner] = None) -> None:
        self._runner = runner or subprocess.run

    def _run(self, args: list[str]) -> str:
        try:
            result = self._runner(
                ["kubectl", *args],
                check=True,
                capture_output=True,
                text=True,
            )
        except (OSError, subprocess.CalledProcessError) as error:
            raise KubernetesToolError(f"Falha ao consultar Kubernetes: {error}") from error
        return result.stdout

    def pod_status(self, namespace: str, pod: str) -> dict[str, Any]:
        output = self._run(["get", "pod", pod, "-n", namespace, "-o", "json"])
        try:
            return json.loads(output)
        except json.JSONDecodeError as error:
            raise KubernetesToolError("kubectl retornou JSON invalido para o pod.") from error

    def pod_logs(self, namespace: str, pod: str, *, tail: int = 100) -> str:
        return self._run(
            ["logs", pod, "-n", namespace, f"--tail={tail}"]
        )

    def events(self, namespace: str) -> list[dict[str, Any]]:
        output = self._run(
            ["get", "events", "-n", namespace, "-o", "json"]
        )
        try:
            result = json.loads(output)
        except json.JSONDecodeError as error:
            raise KubernetesToolError("kubectl retornou JSON invalido para eventos.") from error
        return result.get("items", [])
