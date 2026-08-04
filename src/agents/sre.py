from dataclasses import dataclass

from .architect import ArchitectResult
from .build import BuildResult


@dataclass
class SREResult:
    reliability_checks: list[str]
    operational_policies: list[str]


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
