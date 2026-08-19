import unittest

from fastapi.testclient import TestClient

from src.api import app


class ApiTests(unittest.TestCase):
    def test_health_endpoint(self) -> None:
        client = TestClient(app)

        response = client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_aiops_diagnose_endpoint(self) -> None:
        client = TestClient(app)

        response = client.post(
            "/aiops/diagnose",
            json={"service": "checkout-api", "request": "Qual foi a latencia do checkout-api nos ultimos 15 minutos?"},
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["service"], "checkout-api")
        self.assertIn("intent", data)
        self.assertIn("promql", data)

    def test_aiops_incident_endpoint(self) -> None:
        client = TestClient(app)

        response = client.post(
            "/aiops/incident",
            json={
                "service": "checkout-api",
                "metrics": {
                    "resultType": "vector",
                    "result": [{"value": [1700000000, "0.97"]}],
                },
                "logs": {
                    "resultType": "streams",
                    "result": [{"values": [["1700000001", "level=error request timeout"]]}],
                },
                "traces": {
                    "data": [{"traceID": "trace-42", "spans": [{"duration": 3200}]}],
                },
            },
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["title"], "Degradacao observada em checkout-api")
        self.assertEqual(data["severity"], "high")
        self.assertIn("symptoms", data)
        self.assertIn("evidence", data)
        self.assertIn("recommended_actions", data)


if __name__ == "__main__":
    unittest.main()
