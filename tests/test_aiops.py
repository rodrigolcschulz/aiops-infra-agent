import unittest

from src.agents.aiops import AIOpsAgent


class AIOpsTests(unittest.TestCase):
    def test_translate_latency_request_to_promql(self) -> None:
        insight = AIOpsAgent().translate("Qual foi a latencia do checkout-api nos ultimos 15 minutos?")

        self.assertEqual(insight.intent, "latency")
        self.assertIn("histogram_quantile", insight.promql)
        self.assertIn("checkout-api", insight.promql)
        self.assertGreaterEqual(insight.confidence, 0.75)

    def test_translate_error_logs_to_logql(self) -> None:
        insight = AIOpsAgent().translate("Mostre os logs de erro do checkout-api")

        self.assertEqual(insight.intent, "error_logs")
        self.assertIn("error", insight.logql.lower())
        self.assertGreaterEqual(insight.confidence, 0.8)

    def test_correlates_metrics_logs_and_traces_into_incident(self) -> None:
        metrics = {
            "resultType": "vector",
            "result": [{"metric": {"service": "checkout-api"}, "value": [1700000000, "0.97"]}],
        }
        logs = {
            "resultType": "streams",
            "result": [{"values": [["1700000000", "level=error request timeout"], ["1700000001", "level=error request timeout"]]}],
        }
        traces = {
            "data": [{"traceID": "trace-42", "spans": [{"operationName": "checkout", "duration": 3200}]}],
        }

        incident = AIOpsAgent().analyze_incident(
            service="checkout-api",
            metrics=metrics,
            logs=logs,
            traces=traces,
        )

        self.assertEqual(incident.severity, "high")
        self.assertTrue(any("latencia" in item.lower() or "tempo" in item.lower() for item in incident.hypotheses))
        self.assertTrue(any(item.source == "prometheus" for item in incident.evidence))
        self.assertTrue(any(item.source == "loki" for item in incident.evidence))
        self.assertTrue(any(item.source == "jaeger" for item in incident.evidence))
        self.assertEqual(incident.recommended_actions[0].mode, "dry_run")

    def test_rejects_empty_request(self) -> None:
        with self.assertRaises(ValueError):
            AIOpsAgent().translate("   ")


if __name__ == "__main__":
    unittest.main()
