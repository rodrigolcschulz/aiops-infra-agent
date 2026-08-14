import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.audit import AuditLog
from src.llm.ollama import OllamaClient, OllamaConfig
from src.schemas import Action, Evidence, Incident


class FoundationTests(unittest.TestCase):
    def test_incident_serializes_nested_contracts(self) -> None:
        evidence = Evidence.now(
            source="prometheus",
            query="up{job='checkout'}",
            subject="checkout-api",
            data={"value": 0},
        )
        action = Action(
            action_type="kubernetes_patch",
            target="checkout-api",
            description="Aumentar replicas",
        )
        incident = Incident(
            title="Checkout indisponivel",
            severity="high",
            symptoms=["HTTP 500"],
            evidence=[evidence],
            recommended_actions=[action],
        )

        serialized = incident.to_dict()

        self.assertEqual(serialized["evidence"][0]["source"], "prometheus")
        self.assertEqual(serialized["recommended_actions"][0]["mode"], "dry_run")
        self.assertTrue(serialized["approval_required"])

    def test_audit_log_writes_json_lines(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "audit.jsonl"
            AuditLog(path).record("tool_call", tool="prometheus", success=True)

            record = json.loads(path.read_text(encoding="utf-8"))

        self.assertEqual(record["event"], "tool_call")
        self.assertEqual(record["details"]["tool"], "prometheus")

    def test_ollama_config_reads_environment(self) -> None:
        with patch.dict(
            os.environ,
            {
                "OLLAMA_BASE_URL": "http://ollama:11434",
                "OLLAMA_MODEL": "qwen2.5",
                "OLLAMA_TIMEOUT_SECONDS": "12",
            },
            clear=False,
        ):
            config = OllamaConfig.from_env()

        self.assertEqual(config.base_url, "http://ollama:11434")
        self.assertEqual(config.model, "qwen2.5")
        self.assertEqual(config.timeout_seconds, 12.0)

    def test_ollama_client_parses_generation_response(self) -> None:
        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc_value, traceback):
                return False

            def read(self):
                return b'{"response":"diagnostico local"}'

        with patch("src.llm.ollama.urlopen", return_value=FakeResponse()):
            response = OllamaClient(OllamaConfig()).generate("Analise o incidente")

        self.assertEqual(response, "diagnostico local")


if __name__ == "__main__":
    unittest.main()
