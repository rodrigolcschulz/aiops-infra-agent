import json
import os
import threading
import time
from contextlib import contextmanager, nullcontext
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

try:
    from opentelemetry import trace
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
except ImportError:
    trace = None


def create_tracer():
    if trace is None:
        return None
    endpoint = os.getenv(
        "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
        "http://jaeger:4318/v1/traces",
    )
    provider = TracerProvider(
        resource=Resource.create(
            {"service.name": os.getenv("OTEL_SERVICE_NAME", "aiops-demo-app")}
        )
    )
    provider.add_span_processor(
        BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint))
    )
    trace.set_tracer_provider(provider)
    return trace.get_tracer("aiops.demo-app")


tracer = create_tracer()


@contextmanager
def request_span(route: str):
    if tracer is None:
        with nullcontext() as span:
            yield span
        return
    with tracer.start_as_current_span(f"GET {route}") as span:
        span.set_attribute("http.request.method", "GET")
        span.set_attribute("url.path", route)
        yield span


class Metrics:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._requests = {}
        self._errors = {}
        self._duration_sum = {}
        self._duration_count = {}

    def observe(self, path: str, status: int, duration: float) -> None:
        with self._lock:
            key = (path, str(status))
            self._requests[key] = self._requests.get(key, 0) + 1
            if status >= 500:
                self._errors[path] = self._errors.get(path, 0) + 1
            self._duration_sum[path] = self._duration_sum.get(path, 0.0) + duration
            self._duration_count[path] = self._duration_count.get(path, 0) + 1

    def render(self) -> str:
        lines = [
            "# HELP demo_http_requests_total Total HTTP requests.",
            "# TYPE demo_http_requests_total counter",
        ]
        with self._lock:
            for (path, status), value in sorted(self._requests.items()):
                lines.append(
                    f'demo_http_requests_total{{path="{path}",status="{status}"}} {value}'
                )
            lines.extend(
                [
                    "# HELP demo_http_errors_total Total HTTP server errors.",
                    "# TYPE demo_http_errors_total counter",
                ]
            )
            for path, value in sorted(self._errors.items()):
                lines.append(f'demo_http_errors_total{{path="{path}"}} {value}')
            lines.extend(
                [
                    "# HELP demo_http_request_duration_seconds_sum Total request duration.",
                    "# TYPE demo_http_request_duration_seconds_sum counter",
                    "# HELP demo_http_request_duration_seconds_count Total observed requests.",
                    "# TYPE demo_http_request_duration_seconds_count counter",
                ]
            )
            for path in sorted(self._duration_sum):
                lines.append(
                    f'demo_http_request_duration_seconds_sum{{path="{path}"}} '
                    f'{self._duration_sum[path]:.6f}'
                )
                lines.append(
                    f'demo_http_request_duration_seconds_count{{path="{path}"}} '
                    f'{self._duration_count[path]}'
                )
        return "\n".join(lines) + "\n"


metrics = Metrics()


def write_log(event: str, **details: object) -> None:
    record = {"event": event, "timestamp": time.time(), **details}
    print(json.dumps(record, ensure_ascii=True), flush=True)


class DemoHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        started_at = time.perf_counter()
        route = urlparse(self.path).path
        with request_span(route) as span:
            status = 200
            body = "ok\n"
            content_type = "text/plain; charset=utf-8"
            try:
                if route == "/health":
                    body = "healthy\n"
                elif route == "/metrics":
                    body = metrics.render()
                    content_type = "text/plain; version=0.0.4"
                elif route == "/fail":
                    status = 500
                    body = "simulated failure\n"
                elif route == "/slow":
                    time.sleep(1.0)
                    body = "slow response\n"
                elif route != "/":
                    status = 404
                    body = "not found\n"
            except Exception as error:
                status = 500
                body = "internal error\n"
                write_log("request_error", path=route, error=str(error))
            duration = time.perf_counter() - started_at
            if route != "/metrics":
                metrics.observe(route, status, duration)
            if span is not None:
                span.set_attribute("http.response.status_code", status)
                span.set_attribute("http.server.duration_seconds", duration)
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body.encode("utf-8"))))
            self.end_headers()
            self.wfile.write(body.encode("utf-8"))
            write_log("request", path=route, status=status, duration_seconds=round(duration, 6))

    def log_message(self, format_string: str, *args: object) -> None:
        return


def main() -> None:
    host = os.getenv("DEMO_APP_HOST", "0.0.0.0")
    port = int(os.getenv("DEMO_APP_PORT", "8000"))
    server = ThreadingHTTPServer((host, port), DemoHandler)
    write_log("server_started", host=host, port=port)
    server.serve_forever()


if __name__ == "__main__":
    main()
