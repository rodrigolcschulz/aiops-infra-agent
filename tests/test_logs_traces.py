import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import subprocess

from src.agents.sre import SREAgent
from src.tools.jaeger import JaegerClient, JaegerConfig
from src.tools.kubernetes import KubernetesReadOnlyClient
from src.tools.loki import LokiClient, LokiConfig
from src.tools.runbooks import RunbookStore


class LogsAndTracesTests(unittest.TestCase):
    def test_loki_query_range_returns_data(self) -> None:
        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc_value, traceback):
                return False

            def read(self):
                return b'{"status":"success","data":{"resultType":"streams","result":[]}}'

        with patch("src.tools.loki.urlopen", return_value=FakeResponse()) as open_url:
            result = LokiClient(LokiConfig()).query_range('{app="checkout"}')

        self.assertEqual(result["resultType"], "streams")
        self.assertIn("query=", open_url.call_args.args[0].full_url)

    def test_jaeger_traces_returns_data(self) -> None:
        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc_value, traceback):
                return False

            def read(self):
                return b'{"data":[],"total":0,"limit":20,"offset":0}'

        with patch("src.tools.jaeger.urlopen", return_value=FakeResponse()) as open_url:
            result = JaegerClient(JaegerConfig()).traces("checkout-api")

        self.assertEqual(result["data"], [])
        self.assertIn("service=checkout-api", open_url.call_args.args[0].full_url)

    def test_clients_reject_invalid_limits(self) -> None:
        with self.assertRaises(ValueError):
            LokiClient().query_range("{app=\"checkout\"}", limit=0)
        with self.assertRaises(ValueError):
            JaegerClient().traces("checkout-api", limit=101)

    def test_sre_diagnosis_includes_logs_and_traces(self) -> None:
        pod = {"status": {"phase": "Running", "containerStatuses": []}}

        def runner(command, **kwargs):
            if command[1:3] == ["get", "pod"]:
                output = json.dumps(pod)
            elif command[1:3] == ["get", "events"]:
                output = json.dumps({"items": []})
            else:
                output = "checkout request failed"
            return subprocess.CompletedProcess(command, 0, output, "")

        class FakeLoki:
            def query_range(self, query):
                return {"resultType": "streams", "result": [{"values": []}]}

        class FakeJaeger:
            def traces(self, service, *, lookback):
                return {"data": [{"traceID": "abc"}], "total": 1}

        with tempfile.TemporaryDirectory() as directory:
            incident = SREAgent().diagnose(
                namespace="aiops-demo",
                pod="checkout-api-123",
                service="checkout-api",
                kubernetes=KubernetesReadOnlyClient(runner=runner),
                runbooks=RunbookStore(Path(directory)),
                loki=FakeLoki(),
                log_query='{app="checkout-api"}',
                jaeger=FakeJaeger(),
            )

        sources = {item.source for item in incident.evidence}
        self.assertIn("loki", sources)
        self.assertIn("jaeger", sources)


if __name__ == "__main__":
    unittest.main()
