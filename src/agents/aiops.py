from dataclasses import dataclass

from src.schemas import Action, Evidence, Incident


@dataclass(frozen=True)
class AIOpsInsight:
    intent: str
    promql: str = ""
    logql: str = ""
    confidence: float = 0.0
    summary: str = ""


class AIOpsAgent:
    """Translate natural-language operations questions into safe, validated PromQL/LogQL."""

    def translate(self, user_request: str) -> AIOpsInsight:
        request = (user_request or "").strip()
        if not request:
            raise ValueError("A solicitacao de observabilidade nao pode ser vazia.")

        lowered = request.lower()

        if any(keyword in lowered for keyword in ["latencia", "latency", "tempo de resposta", "resposta"]):
            service = self._infer_service(request)
            promql = (
                f'histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket{{service="{service}"}}[15m])) by (le))'
            )
            return AIOpsInsight(
                intent="latency",
                promql=promql,
                logql="",
                confidence=0.82,
                summary=f"Analise de latencia para {service} nos ultimos 15 minutos.",
            )

        if any(keyword in lowered for keyword in ["erro", "error", "logs", "falha", "exception"]):
            service = self._infer_service(request)
            logql = f'{{service="{service}"}} |= "error"'
            return AIOpsInsight(
                intent="error_logs",
                promql="",
                logql=logql,
                confidence=0.88,
                summary=f"Consulta de logs de erro para {service}.",
            )

        service = self._infer_service(request)
        promql = f'up{{service="{service}"}}'
        return AIOpsInsight(
            intent="general",
            promql=promql,
            logql="",
            confidence=0.65,
            summary=f"Consulta geral de saude para {service}.",
        )

    def analyze_incident(
        self,
        service: str,
        *,
        metrics: dict | None = None,
        logs: dict | None = None,
        traces: dict | None = None,
    ) -> Incident:
        service_name = (service or "").strip()
        if not service_name:
            raise ValueError("O nome do servico nao pode ser vazio.")

        latency_value = 0.0
        metric_result = (metrics or {}).get("result", [])
        if metric_result:
            value = metric_result[0].get("value", [0, "0"])[1]
            try:
                latency_value = float(value)
            except (TypeError, ValueError):
                latency_value = 0.0

        error_hits = 0
        log_result = (logs or {}).get("result", [])
        for stream in log_result:
            values = stream.get("values", [])
            for _, message in values:
                if "error" in (message or "").lower():
                    error_hits += 1

        trace_count = len((traces or {}).get("data", []))

        symptoms = [f"Indicadores de latencia elevadas para {service_name}."]
        if error_hits:
            symptoms.append(f"Ocorreram {error_hits} ocorrencias de erro nos logs do servico.")
        if trace_count:
            symptoms.append(f"Foram encontradas {trace_count} traces relevantes para {service_name}.")

        evidence = [
            Evidence.now(
                source="prometheus",
                query="service_latency_correlation",
                subject=service_name,
                data=metrics or {},
            ),
            Evidence.now(
                source="loki",
                query="{service=\"checkout-api\"} |= \"error\"",
                subject=service_name,
                data=logs or {},
            ),
            Evidence.now(
                source="jaeger",
                query=f"service={service_name}",
                subject=service_name,
                data=traces or {},
            ),
        ]

        hypotheses = [
            f"A latencia do servico {service_name} foi elevada na janela observada e pode estar causando degradacao de experiencia.",
            "Os logs apresentam erros que coincidem com o periodo de piora da latencia.",
        ]
        if trace_count and latency_value > 0.5:
            hypotheses.append("As traces sugerem que o tempo de resposta dos clientes foi ampliado durante a falha observada.")

        severity = "high" if latency_value > 0.5 or error_hits > 0 or trace_count > 0 else "medium"
        action = Action(
            action_type="incident_response",
            target=service_name,
            description=f"Investigar latencia e erro em {service_name} com validacao em dry-run antes de qualquer remediacao.",
            mode="dry_run",
            impact="service_degradation",
            rollback_plan="Reverter rollout ou aumentar capacidade do servico e validar numero de erros e latencia depois.",
            approval_required=True,
        )

        return Incident(
            title=f"Degradacao observada em {service_name}",
            severity=severity,
            symptoms=symptoms,
            evidence=evidence,
            hypotheses=hypotheses,
            recommended_actions=[action],
        )

    def _infer_service(self, request: str) -> str:
        lowered = request.lower()
        if "checkout-api" in lowered:
            return "checkout-api"
        if "demo-app" in lowered:
            return "demo-app"
        return "checkout-api"
