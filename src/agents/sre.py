from dataclasses import dataclass
from typing import Optional

from .architect import ArchitectResult
from .build import BuildResult
from ..schemas import Action, Evidence, Incident
from ..tools import (
    JaegerClient,
    KubernetesReadOnlyClient,
    LokiClient,
    PrometheusClient,
    RunbookStore,
)


@dataclass
class SREResult:
    reliability_checks: list[str]
    operational_policies: list[str]
    incident: Optional[Incident] = None


class SREAgent:
    def run(self, architecture: ArchitectResult, build: BuildResult) -> SREResult:
        checks = [
            "HPA configurado e limites de recursos definidos",
            "Liveness/readiness probes configuradas",
            "Observabilidade minima com logs e metricas",
        ]
        policies = [
            "Sem deploy automatico em producao",
            "Mudancas de porta e imagem passam por aprovacao",
            "Apply Terraform apenas com aprovacao humana",
        ]
        return SREResult(reliability_checks=checks, operational_policies=policies)

    def diagnose(
        self,
        namespace: str,
        pod: str,
        service: str,
        kubernetes: KubernetesReadOnlyClient,
        runbooks: RunbookStore,
        prometheus: Optional[PrometheusClient] = None,
        metric_query: Optional[str] = None,
        loki: Optional[LokiClient] = None,
        log_query: Optional[str] = None,
        jaeger: Optional[JaegerClient] = None,
        trace_lookback: str = "1h",
    ) -> Incident:
        pod_data = kubernetes.pod_status(namespace, pod)
        events = kubernetes.events(namespace)
        logs = kubernetes.pod_logs(namespace, pod)
        runbook = runbooks.get(service)
        metrics = None
        if prometheus and metric_query:
            metrics = prometheus.query(metric_query)
        logs_data = None
        if loki and log_query:
            logs_data = loki.query_range(log_query)
        traces_data = None
        if jaeger:
            traces_data = jaeger.traces(service, lookback=trace_lookback)

        phase = pod_data.get("status", {}).get("phase", "Unknown")
        reasons = [
            container.get("state", {}).get("waiting", {}).get("reason")
            for container in pod_data.get("status", {}).get("containerStatuses", [])
        ]
        reasons = [reason for reason in reasons if reason]
        symptoms = [f"Pod {pod} em estado {phase}"]
        if reasons:
            symptoms.append(f"Razoes de container: {', '.join(reasons)}")

        evidence = [
            Evidence.now(
                source="kubernetes",
                query=f"kubectl get pod {pod} -n {namespace} -o json",
                subject=pod,
                data=pod_data,
            ),
            Evidence.now(
                source="kubernetes",
                query=f"kubectl get events -n {namespace} -o json",
                subject=namespace,
                data=events,
            ),
            Evidence.now(
                source="kubernetes",
                query=f"kubectl logs {pod} -n {namespace} --tail=100",
                subject=pod,
                data=logs,
            ),
        ]
        if runbook:
            evidence.append(
                Evidence.now(
                    source="runbook",
                    query=f"runbook_{service}.md",
                    subject=service,
                    data=runbook,
                )
            )
        if metrics is not None:
            evidence.append(
                Evidence.now(
                    source="prometheus",
                    query=metric_query or "",
                    subject=service,
                    data=metrics,
                )
            )
        if logs_data is not None:
            evidence.append(
                Evidence.now(
                    source="loki",
                    query=log_query or "",
                    subject=service,
                    data=logs_data,
                )
            )
        if traces_data is not None:
            evidence.append(
                Evidence.now(
                    source="jaeger",
                    query=f"service={service}&lookback={trace_lookback}",
                    subject=service,
                    data=traces_data,
                )
            )

        hypotheses = [
            f"O estado atual do pod indica falha operacional: {phase}.",
        ]
        if reasons:
            hypotheses.append(
                f"O motivo reportado pelo container deve ser investigado: {', '.join(reasons)}."
            )
        if not runbook:
            hypotheses.append("Nao ha runbook local disponivel para orientar a remediacao.")

        action = Action(
            action_type="kubernetes_remediation",
            target=f"{namespace}/{pod}",
            description="Gerar uma proposta de correcao baseada no diagnostico e validar em dry-run.",
            mode="dry_run",
            impact="potential_service_change",
            rollback_plan="Reverter o manifesto ou restaurar a revisao anterior do deployment.",
        )
        return Incident(
            title=f"Falha operacional em {service}",
            severity="high" if phase in {"Failed", "Unknown"} or reasons else "medium",
            symptoms=symptoms,
            evidence=evidence,
            hypotheses=hypotheses,
            recommended_actions=[action],
        )
