import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import subprocess

from src.agents.sre import SREAgent
from src.tools.kubernetes import KubernetesReadOnlyClient
from src.tools.prometheus import PrometheusClient, PrometheusConfig
from src.tools.runbooks import RunbookStore


class PrometheusTests(unittest.TestCase):
    def test_query_returns_structured_data(self) -> None:
        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc_value, traceback):
                return False

            def read(self):
                return b'{"status":"success","data":{"resultType":"vector","result":[]}}'

        with patch("src.tools.prometheus.urlopen", return_value=FakeResponse()) as open_url:
            result = PrometheusClient(PrometheusConfig()).query("up{job='checkout'}")

        self.assertEqual(result["resultType"], "vector")
        request = open_url.call_args.args[0]
        self.assertIn("/api/v1/query?", request.full_url)
        self.assertIn("up%7Bjob%3D%27checkout%27%7D", request.full_url)

    def test_query_rejects_empty_promql(self) -> None:
        with self.assertRaises(ValueError):
            PrometheusClient().query(" ")

    def test_sre_diagnosis_includes_prometheus_evidence(self) -> None:
        pod = {"status": {"phase": "Running", "containerStatuses": []}}

        def runner(command, **kwargs):
            if command[1:3] == ["get", "pod"]:
                output = json.dumps(pod)
            elif command[1:3] == ["get", "events"]:
                output = json.dumps({"items": []})
            else:
                output = "ok"
            return subprocess.CompletedProcess(command, 0, output, "")

        class FakePrometheus:
            def query(self, query):
                return {"resultType": "vector", "result": [{"value": [1, "0.2"]}]}

        with tempfile.TemporaryDirectory() as directory:
            incident = SREAgent().diagnose(
                namespace="aiops-demo",
                pod="demo-app-123",
                service="demo-app",
                kubernetes=KubernetesReadOnlyClient(runner=runner),
                runbooks=RunbookStore(Path(directory)),
                prometheus=FakePrometheus(),
                metric_query="rate(http_requests_total[5m])",
            )

        prometheus_evidence = [item for item in incident.evidence if item.source == "prometheus"]
        self.assertEqual(len(prometheus_evidence), 1)
        self.assertEqual(prometheus_evidence[0].data["resultType"], "vector")


if __name__ == "__main__":
    unittest.main()
