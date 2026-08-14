import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer

from demo.app import DemoHandler, Metrics


class DemoAppTests(unittest.TestCase):
    def test_metrics_render_prometheus_counters(self) -> None:
        metrics = Metrics()
        metrics.observe("/", 200, 0.25)
        metrics.observe("/fail", 500, 0.5)

        rendered = metrics.render()

        self.assertIn('demo_http_requests_total{path="/",status="200"} 1', rendered)
        self.assertIn('demo_http_errors_total{path="/fail"} 1', rendered)
        self.assertIn('demo_http_request_duration_seconds_count{path="/fail"} 1', rendered)

    def test_http_endpoints_return_expected_statuses(self) -> None:
        server = ThreadingHTTPServer(("127.0.0.1", 0), DemoHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        connection = HTTPConnection("127.0.0.1", server.server_port, timeout=2)
        try:
            connection.request("GET", "/health")
            health_response = connection.getresponse()
            self.assertEqual(health_response.status, 200)
            health_response.read()

            connection.request("GET", "/fail")
            failure_response = connection.getresponse()
            self.assertEqual(failure_response.status, 500)
            failure_response.read()

            connection.request("GET", "/metrics")
            metrics_response = connection.getresponse()
            body = metrics_response.read().decode("utf-8")
            self.assertEqual(metrics_response.status, 200)
            self.assertIn("demo_http_requests_total", body)
        finally:
            connection.close()
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
